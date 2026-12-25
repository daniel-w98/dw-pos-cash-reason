# POS Cash Reasons for Odoo 20

The person at the till takes money out to bring it to the bank or to pay for parking. Odoo stores a free text and books the money to the suspense account. Your accountant sorts it by hand later. With this module they pick a reason, and Odoo books the money to the account of that reason. Free and open source.

**Example** from the demo shop Harbor Shop: cash out of 35.00, reason **Parking and fuel**, note "Van to the market". Odoo books 35.00 to **Fuel and Parking** instead of **Bank Suspense Account**.

Without a reason, or with a reason that has no account, the money goes to the suspense account, as in standard Odoo. See the [user guide](docs/user-guide.md).

## Module

| Module | What it does |
|---|---|
| [POS Cash Reasons](dnw_pos_cash_reason) | Reasons for cash in and out, the booking per reason, and the report **Cash In and Out** |

## Install

1. Download this repository, branch `20.0`, and add its folder to `addons_path`.
2. Restart Odoo. Turn on developer mode and choose **Apps > Update Apps List**.
3. Remove the **Apps** filter, search for **POS Cash Reasons** and press **Activate**.

It needs Point of Sale only. Try new modules on a copy of your database first.

## Good to know

- It is for Odoo 20 only, Community and Enterprise.
- Who may record cash moves does not change: a POS administrator, or a user with Invoicing rights. With employee logins Odoo 20 shows **Cash In/Out** to employees with cashier or manager level access.
- Moves recorded before the installation are not in the report.
- Known limits are in the [module README](dnw_pos_cash_reason/README.md).

## Documents

- [Requirements](docs/requirements.md)
- [User guide](docs/user-guide.md)
- [Functional tests](docs/functional-tests.md)
- [Test report](docs/test-report.md)
- [How we work](docs/TEAM.md)

## Help and contact

Found a problem or missing something? Write to [hello@danielwidjojo.dev](mailto:hello@danielwidjojo.dev). Please add your Odoo version, the edition and the steps.

Need an Odoo implementation, a custom module or training? See [danielwidjojo.dev](https://danielwidjojo.dev).

## Licence

[LGPL-3](LICENSE). Odoo is a trademark of Odoo S.A. This module is not made or endorsed by Odoo S.A.
