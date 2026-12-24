# POS Cash Reasons: test report for Odoo 17

Date: 25 December 2026. Odoo 17.0, Community and Enterprise. Module version 17.0.1.0.0.

**Result: no functional bug is open.**

## Automatic tests

| Database | Tests | Failed | Skipped |
|---|---|---|---|
| Community, with employee logins (`pos_hr`) | 39 | 0 | 1 |
| Enterprise, with employee logins (`pos_hr`) | 39 | 0 | 1 |
| New database with only Point of Sale and employee logins | 39 | 0 | 1 |

The skipped test is the till tour. It needs Chrome and the Python package `websocket-client`, which our test server does not have. We did its steps on the real till instead.

## Screens

Tested on the real till with browser scripts, pictures checked.

| Case | Community | Enterprise |
|---|---|---|
| Reason with a required note, cash in with a reason, free text without a reason: right accounts in the entry | Pass | Pass |
| While the till is offline: Odoo shows its offline message, nothing is recorded, the window stays open | Pass | Pass |
| Phone width of 390 px | Pass | Pass |
| An amount that rounds to zero is refused | Pass | Pass |
| A new and a removed reason show after the till page is reloaded | Pass | Pass |
| Pressing **Confirm** twice makes one move | Pass | Pass |
| List of reasons and list of cash moves | Pass | Pass |
| Free text switched off, negative amount: **Confirm** stays off | Pass | Not run |

Access rights, other companies, other shops, archived reasons and closing the register are covered by the automatic tests.

The module was uninstalled on a test database without an error.

## Not tested

- Employee logins on the till screen. They were tested on the server.
- A real phone or tablet, a receipt printer.
- The report screen with two currencies. A cash journal in another currency was tested on the server.
- Matching a bank drop with a bank statement.
