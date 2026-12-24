from odoo import _, api, models
from odoo.exceptions import UserError


class PosSession(models.Model):
    _inherit = 'pos.session'

    @api.model
    def _pos_ui_models_to_load(self):
        """Send the cash reasons to the till."""
        return super()._pos_ui_models_to_load() + ['dnw.pos.cash.reason']

    def _loader_params_dnw_pos_cash_reason(self):
        """Reasons of this shop. The account is not sent to the till."""
        config = self.config_id
        return {'search_params': {
            'domain': [('company_id', '=', config.company_id.id),
                       '|', ('config_ids', '=', False), ('config_ids', 'in', config.id)],
            'fields': ['name', 'sequence', 'direction', 'note_required'],
        }}

    def _get_pos_ui_dnw_pos_cash_reason(self, params):
        """Read the reasons for the till."""
        return self.env['dnw.pos.cash.reason'].search_read(**params['search_params'])

    def try_cash_in_out(self, _type, amount, reason, extras):
        """Put the reason name in the label and pass the reason to the new line.

        An invalid reason must not raise: the till may still show a reason that
        was changed in the back office. The money then goes to the suspense
        account as in standard Odoo.
        """
        reason_id = extras.get('dnw_reason_id')
        if reason_id:
            # The till does not allow this.
            if any(session.currency_id.compare_amounts(amount, 0) <= 0 for session in self):
                raise UserError(_("The amount must be more than zero."))
            picked = self.env['dnw.pos.cash.reason'].sudo().browse(reason_id).exists()
            name = picked.name or extras.get('dnw_reason_name')
            note = extras.get('dnw_note', reason)
            reason = ': '.join(part for part in (name, note) if part)
        # The amount is the full cash amount: no default tax of the account.
        session = self.with_context(
            dnw_cash_move_reason_id=reason_id or False,
            skip_computed_taxes=bool(reason_id))
        return super(PosSession, session).try_cash_in_out(_type, amount, reason, extras)
