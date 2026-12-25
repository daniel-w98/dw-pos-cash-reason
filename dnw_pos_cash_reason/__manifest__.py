{
    'name': 'POS Cash Reasons',
    'version': '18.0.1.1.0',
    'category': 'Sales/Point of Sale',
    'summary': 'Cash in out with a cash out reason: pick a reason for cash in and out and book it to the right account',
    'description': """
Define reasons for cash in and out, each with a direction, shops and an account.
The person at the till picks a reason and Odoo books the money to its account
instead of the suspense account. Includes a report by reason, shop and cashier.
""",
    'author': 'Daniel Widjojo, danielwidjojo.dev',
    'website': 'https://danielwidjojo.dev',
    'support': 'hello@danielwidjojo.dev',
    'license': 'LGPL-3',
    'depends': ['point_of_sale'],
    'data': [
        'security/ir.model.access.csv',
        'security/dnw_pos_cash_reason_security.xml',
        'views/dnw_pos_cash_reason_views.xml',
        'views/account_bank_statement_line_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'dnw_pos_cash_reason/static/src/**/*',
        ],
        'web.assets_tests': [
            'dnw_pos_cash_reason/static/tests/tours/**/*',
        ],
    },
    'images': ['static/description/cover.png'],
    'installable': True,
    'application': False,
}
