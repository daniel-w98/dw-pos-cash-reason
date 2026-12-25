from odoo import Command
from odoo.tests import new_test_user

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


class DnwCashReasonCommon(AccountTestInvoicingCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.user.group_ids += cls.env.ref('point_of_sale.group_pos_manager')
        cls.company = cls.company_data['company']
        cls.cash_journal = cls.env['account.journal'].create({
            'name': 'Till Cash', 'type': 'cash', 'code': 'TILL',
            'company_id': cls.company.id,
            'loss_account_id': cls.company_data['default_account_expense'].id,
            'profit_account_id': cls.company_data['default_account_revenue'].id,
        })
        cls.cash_method = cls.env['pos.payment.method'].create({
            'name': 'Till Cash', 'type': 'cash', 'journal_id': cls.cash_journal.id,
            'company_id': cls.company.id,
        })
        cls.config = cls.env['pos.config'].create({
            'name': 'Shop A', 'payment_method_ids': [Command.set(cls.cash_method.ids)],
        })
        cls.config_b = cls.env['pos.config'].create({'name': 'Shop B'})

        cls.expense = cls._create_account('dnw100', 'expense')
        cls.income = cls._create_account('dnw200', 'income')
        cls.transfer = cls._create_account('dnw300', 'asset_current', reconcile=True)
        cls.reason_out = cls._create_reason('Parking', 'out', cls.expense)
        cls.reason_in = cls._create_reason('Change money', 'in', cls.income)

        cls.manager = new_test_user(
            cls.env, login='dnw_manager', groups='base.group_user,point_of_sale.group_pos_manager')
        cls.cashier = new_test_user(
            cls.env, login='dnw_cashier', groups='base.group_user,point_of_sale.group_pos_user')

    @classmethod
    def _create_account(cls, code, account_type, **vals):
        return cls.env['account.account'].create({
            'code': code, 'name': code, 'account_type': account_type, **vals})

    @classmethod
    def _create_reason(cls, name, direction, account, **vals):
        return cls.env['dnw.pos.cash.reason'].create({
            'name': name, 'direction': direction, 'account_id': account.id, **vals})

    def _open_session(self, opening=500.0):
        self.config.with_user(self.manager).open_ui()
        session = self.config.current_session_id
        session.set_opening_control(opening, '')
        return session

    def _move(self, session, move_type, amount, reason=None, note='', user=None,
              name=None, **extras):
        """Record a cash move as the till does and return the new line."""
        if reason is not None:
            session = session.with_context(dnw_cash_reason={'id': reason.id, 'name': name})
        before = session.sudo().bank_statement_line_ids
        # a request of the till starts without cached lines
        self.env.flush_all()
        self.env.invalidate_all()
        session.with_user(user or self.manager).try_cash_in_out(
            move_type, amount, note, (user or self.manager).partner_id.id, **extras)
        return session.sudo().bank_statement_line_ids - before

    def _counterpart(self, line):
        return line.move_id.line_ids.filtered(
            lambda aml: aml.account_id != line.journal_id.default_account_id).account_id
