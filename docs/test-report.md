# POS Cash Reasons: test report for Odoo 19

Date: 25 December 2026. Odoo 19.0, Community and Enterprise. Module version 19.0.1.0.0.

**Result: no functional bug is open.**

## Automatic tests

| Database | Tests | Failed | Skipped |
|---|---|---|---|
| Community, with employee logins (`pos_hr`) | 39 | 0 | 1 |
| Enterprise, with employee logins (`pos_hr`) | 39 | 0 | 1 |
| Only Point of Sale and employee logins | 39 | 0 | 1 |

The skipped test is the till tour. It needs Chrome and the Python package `websocket-client`, which our test server does not have. We did its steps on the real till instead.

## Screens

Tested on the real till with browser scripts, pictures checked.

| Case | Community | Enterprise |
|---|---|---|
| Reason with a required note, cash in with a reason, free text without a reason | Pass | Pass |
| Cash out while the till is offline, sent when it is online again | Pass | Pass |
| Phone width of 390 px, also a very long reason name | Pass | Pass |
| An amount that rounds to zero is refused | Pass | Pass |
| A changed reason shows after **Reload Data** | Pass | Pass |
| Pressing **Confirm** twice makes one move | Pass | Pass |
| A reason of another shop is not shown | Pass | Pass |
| Odoo's **Details** window: list and delete a move | Pass | Pass |
| Closing the register: expected cash is right, no false difference | Pass | Pass |
| Free text switched off, zero, negative and wrong amounts, note of only spaces | Pass | Not run |
| Reason archived or deleted before an offline move is sent: suspense account, name kept | Pass | Not run |
| Menus, list, pivot, filters and grouping as POS administrator without Invoicing | Pass | Pass |
| POS user and accountant without Point of Sale do not see the menus | Pass | Pass |

## Access

- A POS administrator without Invoicing can read only the entries of cash in and out, and cannot change them. Setting an account was refused in every way we tried, also by import.
- A POS user cannot change reasons, see their account or record cash moves.
- Reasons, shops and accounts of another company are refused.

## Points found, not changed

- An open till keeps its data until **Reload Data** or until it is opened from the back office. This is how Odoo 19 works.
- Free text with a negative amount is passed to Odoo, which accepts it, as without the module.

## Not tested

- Employee logins on the till screen. They were tested on the server.
- A real phone or tablet, a receipt printer.
- The report screen with two currencies. A cash journal in another currency was tested on the server.
- Matching a bank drop with a bank statement.
