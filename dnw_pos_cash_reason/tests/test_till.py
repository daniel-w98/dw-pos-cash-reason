from odoo.tests import tagged

from odoo.addons.point_of_sale.tests.test_frontend import TestPointOfSaleHttpCommon


@tagged('post_install', '-at_install')
class TestTill(TestPointOfSaleHttpCommon):

    def test_pick_reason_in_cash_window(self):
        """Needs Chrome: skipped by Odoo without it."""
        # Odoo 17 shows Cash In/Out to users with Invoicing rights only.
        self.pos_admin.groups_id += self.env.ref('account.group_account_invoice')
        account = self.env['account.account'].create({
            'code': '699001', 'name': 'Parking', 'account_type': 'expense'})
        reason = self.env['dnw.pos.cash.reason'].create({
            'name': 'Parking', 'account_id': account.id})
        self.main_pos_config.dnw_allow_free_reason = False
        self.main_pos_config.with_user(self.pos_admin).open_ui()
        self.start_tour('/pos/ui?config_id=%d' % self.main_pos_config.id,
                        'dnw_pos_cash_reason_tour', login='pos_admin')
        line = self.env['account.bank.statement.line'].search(
            [('dnw_cash_reason_id', '=', reason.id)])
        self.assertEqual(line.amount, -5.0)
        self.assertEqual(line.move_id.line_ids.filtered('debit').account_id, account)
        self.assertTrue(line.payment_ref.endswith('Parking: station'))
