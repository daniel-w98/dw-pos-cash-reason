from odoo import Command
from odoo.tests import new_test_user

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


class DnwCashReasonCommon(AccountTestInvoicingCommon):

    @classmethod
    def setUpClass(cls, chart_template_ref=None):
        super().setUpClass(chart_template_ref=chart_template_ref)
        cls.env.user.groups_id += cls.env.ref('point_of_sale.group_pos_manager')
        cls.company = cls.company_data['company']
        cls.cash_journal = cls.env['account.journal'].create({
            'name': 'Till Cash', 'type': 'cash', 'code': 'TILL',
            'company_id': cls.company.id,
            'loss_account_id': cls.company_data['default_account_expense'].id,
            'profit_account_id': cls.company_data['default_account_revenue'].id,
        })
        cls.cash_method = cls.env['pos.payment.method'].create({
            'name': 'Till Cash', 'journal_id': cls.cash_journal.id,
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
        # Odoo 17 records cash moves only for users with Invoicing rights.
        cls.recorder = new_test_user(
            cls.env, login='dnw_recorder', groups='base.group_user,'
            'point_of_sale.group_pos_manager,account.group_account_invoice')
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

    def _open_session(self, opening=0.0):
        # An opening amount is booked as a difference line in Odoo 17.
        self.config.with_user(self.manager).open_ui()
        session = self.config.current_session_id
        session.set_cashbox_pos(opening, '')
        return session

    def _move(self, session, move_type, amount, reason=None, note='', user=None,
              name=None, **extras):
        """Record a cash move as the till does and return the new line."""
        extras = {'translatedType': move_type, **extras}
        if reason is not None:
            extras.update(dnw_reason_id=reason.id, dnw_reason_name=name, dnw_note=note)
        before = session.sudo().statement_line_ids
        session.with_user(user or self.recorder).try_cash_in_out(
            move_type, amount, note, extras)
        return session.sudo().statement_line_ids - before

    def _counterpart(self, line):
        return line.move_id.line_ids.filtered(
            lambda aml: aml.account_id != line.journal_id.default_account_id).account_id
