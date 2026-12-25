# POS Cash Reasons: test report for Odoo 20

Date: 25 December 2026. Odoo 20.0, Community and Enterprise. Module version 20.0.1.1.0.

**Result: all automatic tests pass.**

## Automatic tests

Every run is a new database: install, then the module tests.

| Database | Tests | Result |
|---|---|---|
| Community | 42 | 0 failures |
| Community, with employee logins (`pos_hr`) | 42 | 0 failures |
| Community, many apps | 42 | 0 failures |
| Enterprise, many apps | 42 | 0 failures |

The till tour `dnw_pos_cash_reason_tour` passes on Odoo 20 Enterprise. It was started in a browser on the demo company, because the test image has no `websocket-client`. In the runs above it is skipped.

## Screens

| Case | Community | Enterprise |
|---|---|---|
| Cash out with a required note | No errors | No errors |
| Cash in with a reason | No errors | No errors |
| Free text allowed and forbidden by the shop setting | No errors | No errors |
| Cash move made without connection arrives once, with its reason, after reconnecting | No errors | No errors |
| Phone width, also a very long reason name | Pass | Pass |
| An amount that rounds to zero is refused | Pass | Pass |
| A changed reason shows after **Reload Data** | Pass | Pass |
| Pressing **Confirm** twice makes one move | Pass | Pass |
| A reason of another shop is not shown | Pass | Pass |
| Odoo's **Details** window: list and delete a move | Pass | Pass |
| Closing the register: expected cash is right, no false difference | Pass | Pass |
| Menus, list, pivot, filters and grouping of the report | Pass | Pass |
| Who sees the menus | Pass | Pass |
| Employee login on the till: the move shows that employee as cashier | Pass | Pass |

## Install, update and uninstall

On Community: installed alone, updated, uninstalled and installed again without errors. A comparison of tables, fields, views, menus and scheduled actions before and after showed no leftovers.

## Not tested

- A real phone or tablet, a receipt printer.
- The report screen with two currencies.
- Matching a bank drop with a bank statement.
- Speed.
- Upgrade from Odoo 19 to Odoo 20 of a database with data.
