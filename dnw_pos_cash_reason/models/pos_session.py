from odoo import api, models
from odoo.exceptions import UserError


class PosSession(models.Model):
    _inherit = 'pos.session'

    @api.model
    def _load_pos_data_models(self, config):
        """Send the cash reasons to the till."""
        return super()._load_pos_data_models(config) + ['dnw.pos.cash.reason']

    def _prepare_account_bank_statement_line_vals(
            self, session, sign, amount, reason, partner_id, extras):
        """Book a cash move to the account of its reason.

        A move recorded offline arrives later. An invalid reason must not raise,
        because that would block the queue of the till: the money then goes to
        the suspense account as in standard Odoo.
        """
        picked = self.env['dnw.pos.cash.reason']
        reason_id = extras.get('dnw_reason_id')
        if reason_id:
            # The till does not allow this, so it cannot come from its queue.
            if session.currency_id.compare_amounts(amount, 0) <= 0:
                raise UserError(self.env._("The amount must be more than zero."))
            picked = picked.sudo().browse(reason_id).exists()
            name = picked.name or extras.get('dnw_reason_name')
            note = extras.get('dnw_note', reason)
            reason = ': '.join(part for part in (name, note) if part)

        vals = super()._prepare_account_bank_statement_line_vals(
            session, sign, amount, reason, partner_id, extras)
        vals['dnw_is_cash_move'] = True
        if picked and picked.company_id == session.company_id:
            vals['dnw_cash_reason_id'] = picked.id
            if picked._dnw_can_book(session.config_id, 'in' if sign > 0 else 'out'):
                vals['counterpart_account_id'] = picked.account_id.id
        return vals
