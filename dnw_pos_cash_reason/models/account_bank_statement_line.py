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

    # employee_id exists only when pos_hr is installed.
    @api.depends(lambda self: ['dnw_is_cash_move', 'create_uid']
                 + (['employee_id'] if 'employee_id' in self._fields else []))
    def _compute_dnw_cashier_name(self):
        """The employee if one is stored on the move, else the user."""
        for line in self:
            if not line.dnw_is_cash_move:
                line.dnw_cashier_name = False
                continue
            employee = 'employee_id' in line._fields and line.employee_id
            line.dnw_cashier_name = employee.name if employee else line.create_uid.name
