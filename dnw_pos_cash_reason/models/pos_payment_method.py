from odoo import models


class PosPaymentMethod(models.Model):
    _inherit = 'pos.payment.method'

    def _create_cash_payment_line(self, session, amount, account=None, *args, **kwargs):
        """Use the account of the picked reason and mark the line as a cash move."""
        cash_move = self.env.context.get('dnw_cash_move')
        if not cash_move:
            return super()._create_cash_payment_line(session, amount, account, *args, **kwargs)
        reason = self.env['dnw.pos.cash.reason'].sudo().browse(cash_move['reason_id'])
        if reason and reason._dnw_can_book(session.config_id, cash_move['type']):
            account = reason.account_id
        lines = super()._create_cash_payment_line(session, amount, account, *args, **kwargs)
        lines.move_id.statement_line_id.write({
            'dnw_is_cash_move': True, 'dnw_cash_reason_id': reason.id})
        return lines
