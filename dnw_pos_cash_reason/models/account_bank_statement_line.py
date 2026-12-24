from odoo import api, fields, models


class AccountBankStatementLine(models.Model):
    _inherit = 'account.bank.statement.line'

    dnw_cash_reason_id = fields.Many2one(
        'dnw.pos.cash.reason', string="Cash Reason", copy=False, readonly=True,
        ondelete='restrict', index='btree_not_null')
    # Closing a session also creates lines with a session: this marks the moves
    # recorded with the Cash In/Out window.
    dnw_is_cash_move = fields.Boolean(string="Cash In or Out", copy=False, readonly=True)
    dnw_pos_config_id = fields.Many2one(
        related='pos_session_id.config_id', string="Shop", store=True)
    dnw_cashier_name = fields.Char(
        string="Cashier", compute='_compute_dnw_cashier_name', store=True)

    @api.depends('dnw_is_cash_move', 'create_uid')
    def _compute_dnw_cashier_name(self):
        """The user who recorded the move. Odoo 17 does not store the employee."""
        for line in self:
            line.dnw_cashier_name = line.dnw_is_cash_move and line.create_uid.name

    @api.model_create_multi
    def create(self, vals_list):
        """Mark the moves of the Cash In/Out window and book them to the reason."""
        # The key is set by pos.session.try_cash_in_out only.
        if 'dnw_cash_move_reason_id' in self.env.context:
            reason_id = self.env.context['dnw_cash_move_reason_id']
            for vals in vals_list:
                self._dnw_set_cash_move_vals(vals, reason_id)
        return super().create(vals_list)

    def _dnw_set_cash_move_vals(self, vals, reason_id):
        """Add the reason, and its account if the reason may be used for this move."""
        vals['dnw_is_cash_move'] = True
        if not reason_id:
            return
        session = self.env['pos.session'].browse(vals['pos_session_id'])
        reason = self.env['dnw.pos.cash.reason'].sudo().browse(reason_id).exists()
        if reason and reason.company_id == session.company_id:
            vals['dnw_cash_reason_id'] = reason.id
            if reason._dnw_can_book(session.config_id, 'in' if vals['amount'] > 0 else 'out'):
                vals['counterpart_account_id'] = reason.account_id.id
