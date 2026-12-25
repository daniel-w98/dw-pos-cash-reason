from ast import literal_eval

from lxml import etree

from odoo import Command
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import new_test_user, tagged

from .common import DnwCashReasonCommon


@tagged('post_install', '-at_install')
class TestCashReason(DnwCashReasonCommon):

    def assertSuspense(self, line):
        self.assertEqual(self._counterpart(line), self.cash_journal.suspense_account_id)

    # Booking

    def test_cash_out_books_to_reason_account(self):
        session = self._open_session()
        line = self._move(session, 'out', 20.0, self.reason_out, note='station')
        self.assertEqual(line.amount, -20.0)
        self.assertEqual(self._counterpart(line), self.expense)
        self.assertEqual(line.move_id.state, 'posted')
        self.assertTrue(line.is_reconciled)
        self.assertEqual(line.payment_ref, f'{session.name}-out-Parking: station')
        self.assertEqual(line.dnw_cash_reason_id, self.reason_out)
        self.assertEqual(line.dnw_pos_config_id, self.config)
        self.assertEqual(line.dnw_cashier_name, self.manager.name)

    def test_cash_in_books_to_reason_account(self):
        session = self._open_session()
        line = self._move(session, 'in', 50.0, self.reason_in)
        self.assertEqual(line.amount, 50.0)
        self.assertEqual(self._counterpart(line), self.income)
        self.assertEqual(line.payment_ref, f'{session.name}-in-Change money')

    def test_expense_account_with_default_tax(self):
        self.expense.tax_ids = [Command.set(self.tax_purchase_a.ids)]
        line = self._move(self._open_session(), 'out', 20.0, self.reason_out)
        self.assertEqual(len(line.move_id.line_ids), 2)
        self.assertEqual(self._counterpart(line), self.expense)

    def test_without_reason_like_odoo(self):
        session = self._open_session()
        line = self._move(session, 'out', 20.0, note='milk')
        self.assertSuspense(line)
        self.assertEqual(line.payment_ref, f'{session.name}-out-milk')
        self.assertFalse(line.dnw_cash_reason_id)
        self.assertTrue(line.dnw_is_cash_move)

    def test_free_reason_off_is_not_refused_by_server(self):
        # A move that is already in the queue of a till must not be lost.
        self.config.dnw_allow_free_reason = False
        self.assertSuspense(self._move(self._open_session(), 'out', 20.0, note='milk'))

    def test_amount_zero_or_below(self):
        session = self._open_session()
        before = session.bank_statement_line_ids
        for amount in (0.0, -50.0):
            with self.assertRaises(UserError):
                self._move(session, 'out', amount, self.reason_out)
        self.assertEqual(session.bank_statement_line_ids, before)

    def test_note_is_not_refused_by_server(self):
        self.reason_out.note_required = True
        line = self._move(self._open_session(), 'out', 5.0, self.reason_out)
        self.assertEqual(self._counterpart(line), self.expense)

    # A reason that is not valid (any more): suspense account, never an error

    def test_wrong_direction(self):
        line = self._move(self._open_session(), 'in', 20.0, self.reason_out)
        self.assertSuspense(line)
        self.assertIn('-in-Parking', line.payment_ref)

    def test_both_directions(self):
        self.reason_out.direction = 'both'
        line = self._move(self._open_session(), 'in', 20.0, self.reason_out)
        self.assertEqual(self._counterpart(line), self.expense)

    def test_wrong_shop(self):
        self.reason_out.config_ids = self.config_b
        line = self._move(self._open_session(), 'out', 20.0, self.reason_out)
        self.assertSuspense(line)
        self.assertEqual(line.dnw_cash_reason_id, self.reason_out)

    def test_right_shop(self):
        self.reason_out.config_ids = self.config + self.config_b
        line = self._move(self._open_session(), 'out', 20.0, self.reason_out)
        self.assertEqual(self._counterpart(line), self.expense)

    def test_archived_during_session(self):
        session = self._open_session()
        self.reason_out.active = False
        line = self._move(session, 'out', 20.0, self.reason_out, note='x')
        self.assertSuspense(line)
        self.assertIn('Parking: x', line.payment_ref)

    def test_deleted_reason_keeps_the_name_of_the_till(self):
        reason = self._create_reason('Gone', 'out', self.expense)
        session = self._open_session()
        ghost = self.env['dnw.pos.cash.reason'].browse(reason.id)
        reason.unlink()
        line = self._move(session, 'out', 20.0, ghost, note='x', name='Gone')
        self.assertSuspense(line)
        self.assertIn('Gone: x', line.payment_ref)
        self.assertFalse(line.dnw_cash_reason_id)

    def test_reason_without_account(self):
        self.reason_out.account_id = False
        line = self._move(self._open_session(), 'out', 20.0, self.reason_out)
        self.assertSuspense(line)
        self.assertEqual(line.dnw_cash_reason_id, self.reason_out)

    def test_account_no_longer_allowed(self):
        session = self._open_session()
        self.expense.active = False
        self.assertSuspense(self._move(session, 'out', 1.0, self.reason_out))
        self.expense.active = True
        self.expense.account_type = 'liability_current'
        self.assertSuspense(self._move(session, 'out', 1.0, self.reason_out))
        self.expense.account_type = 'expense'
        self.expense.currency_id = self.setup_other_currency('EUR')
        self.assertSuspense(self._move(session, 'out', 1.0, self.reason_out))

    def test_account_became_suspense_account(self):
        session = self._open_session()
        self.env['account.journal'].create({
            'name': 'Other bank', 'type': 'bank', 'code': 'OTHB',
            'suspense_account_id': self.transfer.id})
        reason = self._create_reason('Later', 'out', self.expense)
        self.company.account_journal_suspense_account_id = self.expense
        line = self._move(session, 'out', 1.0, reason)
        self.assertSuspense(line)
        self.assertEqual(line.dnw_cash_reason_id, reason)

    # Allowed and refused accounts

    def test_allowed_accounts(self):
        for index, account_type in enumerate((
                'expense', 'expense_other', 'expense_depreciation',
                'expense_direct_cost', 'income', 'income_other', 'equity')):
            account = self._create_account(f'dnwa{index}', account_type)
            self._create_reason(account_type, 'out', account)
        self._create_reason('Bank drop', 'out', self.transfer)

    def test_refused_account_types(self):
        for index, account_type in enumerate((
                'asset_receivable', 'liability_payable', 'asset_cash',
                'liability_credit_card', 'asset_non_current', 'asset_prepayments',
                'asset_fixed', 'liability_current', 'liability_non_current',
                'equity_unaffected', 'off_balance')):
            if account_type == 'equity_unaffected':
                # Odoo allows only one per company.
                account = self.env['account.account'].search(
                    [('account_type', '=', account_type),
                     ('company_ids', 'in', self.company.ids)], limit=1)
                if not account:
                    account = self._create_account(f'dnwr{index}', account_type)
            else:
                account = self._create_account(f'dnwr{index}', account_type)
            with self.subTest(account_type), self.assertRaises(ValidationError):
                self.reason_out.account_id = account

    def test_refused_current_asset_not_reconcilable(self):
        account = self._create_account('dnwn1', 'asset_current', reconcile=False)
        with self.assertRaises(ValidationError):
            self.reason_out.account_id = account

    def test_refused_suspense_accounts(self):
        suspense = self.cash_journal.suspense_account_id
        suspense.reconcile = True
        with self.assertRaisesRegex(ValidationError, 'suspense'):
            self.reason_out.account_id = suspense
        # Also the suspense account of an archived journal.
        self.env['account.journal'].create({
            'name': 'Old bank', 'type': 'bank', 'code': 'OLDB', 'active': False,
            'suspense_account_id': self.transfer.id})
        with self.assertRaisesRegex(ValidationError, 'suspense'):
            self.reason_out.account_id = self.transfer

    def test_refused_archived_account(self):
        self.income.active = False
        with self.assertRaisesRegex(ValidationError, 'archived'):
            self.reason_out.account_id = self.income

    def test_refused_other_currency(self):
        self.income.currency_id = self.setup_other_currency('EUR')
        with self.assertRaisesRegex(ValidationError, 'currency'):
            self.reason_out.account_id = self.income

    # Companies and rights

    def test_two_companies(self):
        other = self.setup_other_company()
        company_b = other['company']
        with self.assertRaisesRegex(ValidationError, 'another company'):
            self.reason_out.account_id = other['default_account_expense']
        reason_b = self.env['dnw.pos.cash.reason'].with_company(company_b).create({
            'name': 'B only', 'company_id': company_b.id,
            'account_id': other['default_account_expense'].id})
        with self.assertRaises(UserError):
            reason_b.config_ids = self.config
        # Users of company A do not see reasons of company B.
        seen = self.env['dnw.pos.cash.reason'].with_user(self.cashier).search([])
        self.assertIn(self.reason_out, seen)
        self.assertNotIn(reason_b, seen)
        # Company B's reason from the till of company A: no error, no link.
        line = self._move(self._open_session(), 'out', 20.0, reason_b)
        self.assertSuspense(line)
        self.assertFalse(line.dnw_cash_reason_id)

    def test_account_of_parent_company_in_branch(self):
        branch = self.env['res.company'].create({
            'name': 'Branch', 'parent_id': self.company.id})
        self.env.user.company_ids |= branch
        self._create_reason('Branch parking', 'out', self.expense, company_id=branch.id)

    def test_cashier_reads_only(self):
        reason = self.reason_out.with_user(self.cashier)
        self.assertEqual(reason.name, 'Parking')
        with self.assertRaises(AccessError):
            reason.name = 'Other'
        with self.assertRaises(AccessError):
            reason.create({'name': 'New'})

    def test_cashier_does_not_see_the_account(self):
        reason = self.reason_out.with_user(self.cashier)
        self.assertEqual(reason.read(['name'])[0]['name'], 'Parking')
        with self.assertRaises(AccessError):
            reason.read(['account_id'])
        with self.assertRaises(AccessError):
            reason.search([('account_id.code', '=like', 'dnw%')])

    def test_amount_that_rounds_to_zero(self):
        session = self._open_session()
        with self.assertRaises(UserError):
            self._move(session, 'out', 0.001, self.reason_out)

    def test_manager_without_accounting_rights(self):
        Reason = self.env['dnw.pos.cash.reason'].with_user(self.manager)
        reason = Reason.create({'name': 'Milk', 'account_id': False})
        reason.write({'name': 'Milk and coffee', 'note_required': True,
                      'config_ids': [Command.set(self.config.ids)], 'direction': 'both'})
        with self.assertRaises(AccessError):
            reason.account_id = self.expense
        with self.assertRaises(AccessError):
            self.reason_out.with_user(self.manager).account_id = False
        with self.assertRaises(AccessError):
            Reason.create({'name': 'Sneaky', 'account_id': self.expense.id})
        with self.assertRaises(AccessError):
            Reason.with_context(default_account_id=self.expense.id).create({'name': 'Sneaky'})
        # Duplicating does not copy the account.
        self.assertFalse(self.reason_out.with_user(self.manager).copy().account_id)

    def test_manager_with_invoicing_sets_account(self):
        user = new_test_user(
            self.env, login='dnw_acc',
            groups='base.group_user,point_of_sale.group_pos_manager,account.group_account_invoice')
        reason = self.env['dnw.pos.cash.reason'].with_user(user).create(
            {'name': 'Milk', 'account_id': self.expense.id})
        reason.account_id = self.income
        self.assertEqual(reason.account_id, self.income)

    def test_cash_move_rights_unchanged(self):
        session = self._open_session()
        with self.assertRaises(AccessError):
            self._move(session, 'out', 1.0, self.reason_out, user=self.cashier)
        invoicing = new_test_user(
            self.env, login='dnw_inv',
            groups='base.group_user,point_of_sale.group_pos_user,account.group_account_invoice')
        line = self._move(session, 'out', 1.0, self.reason_out, user=invoicing)
        self.assertEqual(self._counterpart(line), self.expense)

    # Closing

    def _close(self, session, counted):
        result = session.close_session_from_ui({self.cash_method.id: counted})
        self.assertTrue(result['status'], result)
        self.assertEqual(session.state, 'closed')

    def _moves_then_close(self, missing):
        session = self._open_session(500.0)
        self._move(session, 'out', 100.0, self._create_reason('Drop', 'out', self.transfer))
        self._move(session, 'out', 20.0, self.reason_out)
        self._move(session, 'in', 50.0, self.reason_in)
        self._move(session, 'out', 3.0, note='free')
        self.assertEqual(session.get_closing_control_data()['default_cash_details']['amount'], 427.0)
        self._close(session, 427.0 - missing)
        return session

    def test_closing_without_difference(self):
        session = self._moves_then_close(0.0)
        self.assertEqual(session.bank_statement_id.balance_end, 427.0)
        # the first line is the opening amount
        self.assertEqual(session.bank_statement_line_ids.sorted('id').mapped('amount'), [500.0, -100.0, -20.0, 50.0, -3.0])

    def test_closing_with_five_missing(self):
        session = self._moves_then_close(5.0)
        difference = session.bank_statement_line_ids.filtered(lambda l: not l.dnw_is_cash_move).sorted('id')
        # Odoo 20 also books the opening amount as a line
        self.assertEqual(difference.mapped('amount'), [500.0, -5.0])
        # The closing line is not a cash move of the report.
        self.assertFalse(any(difference.mapped('dnw_cashier_name')))

    # Settings, till data, report

    def test_setting(self):
        self.assertTrue(self.config.dnw_allow_free_reason)
        settings = self.env['res.config.settings'].create({'pos_config_id': self.config.id})
        settings.pos_dnw_allow_free_reason = False
        settings.execute()
        self.assertFalse(self.config.dnw_allow_free_reason)

    def test_data_sent_to_till(self):
        shop_b = self._create_reason('Shop B only', 'out', self.expense,
                                     config_ids=[Command.set(self.config_b.ids)])
        session = self._open_session()
        session = session.with_user(self.cashier)
        loaded = session.load_data({})
        self.assertTrue(loaded['pos.config']['records'][0]['dnw_allow_free_reason'])
        data = loaded['dnw.pos.cash.reason']['records']
        self.assertEqual({r['name'] for r in data}, {'Parking', 'Change money'})
        self.assertNotIn('account_id', data[0])
        self.reason_in.active = False
        removed = session.filter_local_data(
            {'dnw.pos.cash.reason': (self.reason_out + self.reason_in + shop_b).ids})
        self.assertEqual(set(removed['dnw.pos.cash.reason']), set((self.reason_in + shop_b).ids))

    def test_filter_without_reason(self):
        """The filter of the report finds only the moves where nobody picked a reason."""
        session = self._open_session()
        self._move(session, 'out', 20.0, self.reason_out)
        self._move(session, 'out', 5.0)
        view = self.env.ref('dnw_pos_cash_reason.dnw_cash_move_view_search')
        filter_node = etree.fromstring(view.arch).find(".//filter[@name='no_reason']")
        lines = self.env['account.bank.statement.line'].search(
            [('dnw_is_cash_move', '=', True), ('pos_session_id', '=', session.id)]
            + literal_eval(filter_node.get('domain')))
        self.assertEqual(lines.mapped('amount'), [-5.0])

    def test_report_as_manager(self):
        session = self._open_session()
        self._move(session, 'out', 20.0, self.reason_out)
        self._move(session, 'out', 5.0, self.reason_out)
        self._move(session, 'in', 50.0, self.reason_in)
        action = self.env.ref('dnw_pos_cash_reason.dnw_cash_move_action')
        Line = self.env['account.bank.statement.line'].with_user(self.manager)
        domain = [('dnw_is_cash_move', '=', True), ('pos_session_id', '=', session.id)]
        groups = dict(Line._read_group(domain, ['dnw_cash_reason_id'], ['amount:sum']))
        self.assertEqual({r.name: total for r, total in groups.items()},
                         {'Parking': -25.0, 'Change money': 50.0})
        for groupby in ('dnw_pos_config_id', 'dnw_cashier_name', 'date:day'):
            self.assertEqual(len(Line.formatted_read_group(domain, [groupby], ['amount:sum'])), 1)
        views = Line.get_views(
            action.views + [(action.search_view_id.id, 'search')])
        self.assertEqual(set(views['views']), {'list', 'pivot', 'search'})
        rows = Line.web_search_read(domain, {
            'date': {}, 'dnw_cashier_name': {}, 'amount': {}, 'payment_ref': {},
            'dnw_pos_config_id': {'fields': {'display_name': {}}},
            'pos_session_id': {'fields': {'display_name': {}}},
            'dnw_cash_reason_id': {'fields': {'display_name': {}}},
        })
        self.assertEqual(rows['length'], 3)

    def test_entry_access_is_read_only_and_for_managers(self):
        line = self._move(self._open_session(), 'out', 20.0, self.reason_out)
        move = line.move_id
        move.with_user(self.manager).check_access('read')
        with self.assertRaises(AccessError):
            move.with_user(self.cashier).check_access('read')
        with self.assertRaises(AccessError):
            move.with_user(self.manager).check_access('write')
        other = self.init_invoice('in_invoice', amounts=[10.0])
        with self.assertRaises(AccessError):
            other.with_user(self.manager).check_access('read')

    def test_reason_form_for_manager(self):
        Reason = self.env['dnw.pos.cash.reason'].with_user(self.manager)
        Reason.get_views([(False, 'list'), (False, 'form'), (False, 'search')])
        data = self.reason_out.with_user(self.manager).web_read(
            {'account_id': {'fields': {'display_name': {}}}})
        self.assertEqual(data[0]['account_id']['id'], self.expense.id)

    def test_employee_is_cashier_with_pos_hr(self):
        if 'employee_id' not in self.env['account.bank.statement.line']._fields:
            self.skipTest('pos_hr is not installed')
        self.config.module_pos_hr = True
        employee = self.env['hr.employee'].sudo().create({
            'name': 'Till Employee', 'company_id': self.company.id})
        # Odoo's own pos_hr needs accounting rights to write the employee
        self.manager.group_ids += self.env.ref('account.group_account_user') + self.env.ref('account.group_account_invoice')
        line = self._move(self._open_session(), 'out', 20.0, self.reason_out,
                          note='n', employee_id=employee.id)
        self.assertEqual(line.employee_id, employee)
        self.assertEqual(line.dnw_cashier_name, 'Till Employee')
        self.assertEqual(self._counterpart(line), self.expense)
        self.assertEqual(line.dnw_cash_reason_id, self.reason_out)
