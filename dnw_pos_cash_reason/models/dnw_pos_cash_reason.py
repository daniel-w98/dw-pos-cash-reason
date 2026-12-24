from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError
from odoo.fields import Domain

# Account types a reason may book to. A current asset is allowed only when it
# can be reconciled (a transfer account).
ALLOWED_ACCOUNT_TYPES = (
    'expense', 'expense_other', 'expense_depreciation', 'expense_direct_cost',
    'income', 'income_other', 'equity',
)


class DnwPosCashReason(models.Model):
    _name = 'dnw.pos.cash.reason'
    _description = "POS Cash In and Out Reason"
    _inherit = ['pos.load.mixin']
    _order = 'sequence, id'
    _check_company_auto = True

    name = fields.Char(required=True, translate=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        'res.company', required=True, default=lambda self: self.env.company)
    direction = fields.Selection(
        [('out', "Cash Out"), ('in', "Cash In"), ('both', "Cash In and Out")],
        required=True, default='out')
    account_id = fields.Many2one(
        'account.account', string="Account", check_company=True, copy=False,
        ondelete='restrict', groups='point_of_sale.group_pos_manager',
        domain=[
            '|', ('account_type', 'in', ALLOWED_ACCOUNT_TYPES),
            '&', ('account_type', '=', 'asset_current'), ('reconcile', '=', True),
        ],
        help="The money is booked to this account. Without an account it goes "
             "to the suspense account.")
    config_ids = fields.Many2many(
        'pos.config', string="Shops", check_company=True,
        help="Leave empty to use the reason in all shops of the company.")
    note_required = fields.Boolean(string="Note Required")

    @api.constrains('account_id', 'company_id')
    def _check_account_id(self):
        """Refuse accounts that would give a wrong booking."""
        for reason in self.filtered('account_id'):
            error = reason._dnw_account_error()
            if error:
                raise ValidationError(self.env._(
                    "Account %(account)s cannot be used on a cash reason: %(error)s",
                    account=reason.account_id.sudo().display_name, error=error))

    @api.model_create_multi
    def create(self, vals_list):
        """Check accounting rights after create, so that defaults count too."""
        reasons = super().create(vals_list)
        if reasons.sudo().account_id:
            reasons._dnw_check_account_rights()
        return reasons

    def write(self, vals):
        """Only accounting users may change the account."""
        if 'account_id' in vals:
            self._dnw_check_account_rights()
        return super().write(vals)

    def _dnw_check_account_rights(self):
        """Raise if the user may not set the account of a reason."""
        if not self.env.su and not self.env.user.has_group('account.group_account_invoice'):
            raise AccessError(self.env._(
                "Only users with Invoicing rights can set the account of a cash reason."))

    def _dnw_account_error(self):
        """Return why the account is not allowed, or None if it is fine."""
        self.ensure_one()
        account = self.account_id.sudo()
        company = self.company_id.sudo()
        if not account.active:
            return self.env._("it is archived.")
        if not account.filtered_domain(account._check_company_domain(company)):
            return self.env._("it belongs to another company.")
        if account.currency_id and account.currency_id != company.currency_id:
            return self.env._("it uses another currency.")
        if account.account_type not in ALLOWED_ACCOUNT_TYPES and not (
                account.account_type == 'asset_current' and account.reconcile):
            return self.env._(
                "use an expense, income, equity or reconcilable current asset account.")
        journals = self.env['account.journal'].sudo().with_context(active_test=False)
        if account == company.account_journal_suspense_account_id or journals.search_count(
                [('suspense_account_id', '=', account.id)], limit=1):
            return self.env._("it is a suspense account.")
        return None

    def _dnw_can_book(self, config, move_type):
        """Tell if a move of this shop and type ('in' or 'out') goes to the account."""
        self.ensure_one()
        return bool(
            self.active
            and self.account_id
            and (not self.config_ids or config in self.config_ids)
            and self.direction in ('both', move_type)
            and not self._dnw_account_error())

    @api.model
    def _load_pos_data_domain(self, data, config):
        """Load the reasons of this shop."""
        return Domain('company_id', '=', config.company_id.id) & (
            Domain('config_ids', '=', False) | Domain('config_ids', 'in', config.id))

    @api.model
    def _load_pos_data_fields(self, config):
        """The account is not sent to the till."""
        return ['name', 'sequence', 'direction', 'note_required', 'write_date']

    def _unrelevant_records(self, config):
        """Drop archived reasons and reasons of other shops from the till cache."""
        relevant = self.filtered('active').filtered_domain(
            self._load_pos_data_domain({}, config))
        return (self - relevant).ids
