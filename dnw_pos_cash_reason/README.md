# POS Cash Reasons

Pick a reason for cash in and cash out at the till. Odoo books the money to the account of that reason, not to the suspense account. Odoo 20, Community and Enterprise. Depends on Point of Sale only.

## What it does

- A list of reasons, each with a direction, an account, the shops that use it and an optional required note.
- Reason buttons in the **Cash In/Out** window of the till.
- The label of the move starts with the reason name, then the note.
- A report **Cash In and Out** by reason, shop, cashier and date.

Without a reason, or with a reason that has no account, the money goes to the suspense account, as in standard Odoo.

## Set up

1. Install **POS Cash Reasons**.
2. Open **Point of Sale > Configuration > Cash Reasons** and press **New**.
3. Enter a name, for example "Bank drop" or "Parking and fuel".
4. Choose the **Direction**: Cash Out, Cash In, or Cash In and Out.
5. Choose the **Account**. This needs Invoicing rights and POS administrator rights.
6. Choose the **Shops**. Leave empty for all shops of the company.
7. Tick **Note Required** if the person at the till must write a note.
8. Optional: in the Point of Sale settings of a shop, untick **Cash moves without reason** to require a reason from the list.

An open till keeps its data. After a change, press **Reload Data** in the till menu, or open the till again from **Point of Sale > Dashboard**. Reloading the browser page is not enough. **Reload Data** asks first, then downloads all data again. Finish open orders before you press it.

## Daily use

Open the till menu and press the **Cash In/Out** tile. Choose **Cash In** or **Cash Out**, enter the amount, tap a reason, add a note and press **Confirm**. Tap the reason again to unselect it.

**Point of Sale > Reporting > Cash In and Out** (POS administrators) shows the moves as a list or a pivot table. The filter **Without Reason** shows the moves where nobody picked a reason. **Cashier** is the employee, or without employee logins the user who recorded the move.

The [user guide](../docs/user-guide.md) has account examples.

## Allowed accounts

Allowed: expense, income and equity accounts, and current asset accounts that allow reconciliation (for money on the way to the bank).

Refused: customer and vendor accounts, bank, cash and credit card accounts, suspense accounts, Current Year Earnings, other account types, archived accounts, accounts of another company and accounts in another currency than the company.

## When the money goes to the suspense account

A move is never refused because of its reason. It can arrive late, after the till was offline. The money goes to the suspense account, as in standard Odoo, and the label keeps the reason name, when:

- the reason was archived or deleted,
- the reason has no account, or its account is not allowed any more,
- the reason is for another shop, another company or the other direction.

## Who can do what

| Who | Reasons | Account of a reason | Cash in and out |
|---|---|---|---|
| POS user | Read | No | Only with Invoicing rights |
| POS administrator | Read, create, change, delete | Read | Yes |
| POS administrator with Invoicing | Read, create, change, delete | Set and change | Yes |

The right to record cash moves is the standard Odoo one. This module does not change it. With employee logins (`pos_hr`), Odoo 20 shows the button only to employees with cashier or manager level access.

POS administrators can also read the journal entries of cash in and out, without changing them. The report needs this. As with every entry they can read, they can add a message to it.

## Limits

- Odoo 20 only.
- No tax. A purchase with tax still needs a vendor bill.
- A bank drop books only the cash side. Match the deposit on the bank statement as usual.
- **Note Required** and **Cash moves without reason** are checked on the till screen only. The server does not refuse a move for these.
- When a direction has no reasons for the shop, the window works as in standard Odoo, even when cash moves without reason are off.
- The report lists only moves recorded after the module was installed.
- A used reason cannot be deleted. Archive it.
- Duplicating a reason does not copy the account.
- If an accountant changes the account of a booked move, the reason on it stays.
- Employee logins (`pos_hr`) were tested on the server, not on the till screen.

## Technical notes

- Model `dnw.pos.cash.reason`. Fields on `account.bank.statement.line`: `dnw_cash_reason_id`, `dnw_is_cash_move`, `dnw_pos_config_id`, `dnw_cashier_name`. On `pos.config`: `dnw_allow_free_reason`.
- The till sends the reason id and name in the context of `pos.session.try_cash_in_out`. The account is looked up on the server and is never sent to the till.
- The booking passes the account to `pos.payment.method._create_cash_payment_line`.
- With the module, an amount of zero or less is refused for a move with a reason.

## Tests

```
odoo-bin -d TEST_DATABASE -i dnw_pos_cash_reason --test-tags /dnw_pos_cash_reason --stop-after-init
```

Add `pos_hr` to `-i` to also run the employee test. The till tour needs Chrome and the Python package `websocket-client`. Odoo skips it without them. It has not been run on Odoo 20.

## Support and licence

hello@danielwidjojo.dev

LGPL-3. Author: Daniel Widjojo.
