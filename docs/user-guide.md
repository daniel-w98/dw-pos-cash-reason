# POS Cash Reasons: user guide

For Odoo 17, Community and Enterprise. Free, LGPL-3.

The person at the till picks why money goes in or out. Odoo books it to the account of that reason. The examples use the demo shop **Harbor Shop**.

## For the owner: set up the reasons

1. Ask your accountant which accounts to use. Create missing accounts in the chart of accounts.
2. Open **Point of Sale > Configuration > Cash Reasons** and press **New**.
3. Enter **Name**, **Direction** and **Account**. Leave **Shops** empty for all shops. Tick **Note Required** when you want to know more.

![The list of cash reasons](../dnw_pos_cash_reason/static/description/02_reasons_ce.png)

Good examples:

| Reason | Direction | Note | Account | Account type |
|---|---|---|---|---|
| Bank drop | Cash Out | optional | Cash on the Way to the Bank | Current Assets, with **Allow Reconciliation** |
| Parking and fuel | Cash Out | required | Fuel and Parking | Expenses |
| Shop supplies | Cash Out | optional | Shop Supplies | Expenses |
| Change money | Cash In | optional | Cash on the Way to the Bank | Current Assets, with **Allow Reconciliation** |
| Owner adds cash | Cash In | optional | Owner Contribution | Equity |

Only a user with Invoicing rights and POS administrator rights can set the account. A reason without an account still works at the till, but the money goes to the suspense account.

If everybody must pick a reason, open **Point of Sale > Configuration > Settings**, choose the shop and untick **Cash moves without reason**. This menu needs Settings rights (system administrator).

Keep the list short. After you change reasons or this setting, reload the browser page of an open till. To stop using a reason, archive it.

## For the person at the till

You need the same rights as in standard Odoo 17: Invoicing. A POS administrator without Invoicing rights is not enough. With employee logins the employee also needs the manager role. Without these rights you do not see **Cash In/Out**.

1. Open the till menu and press **Cash In/Out**.
2. Choose **Cash In** or **Cash Out**.
3. Enter the amount.
4. Tap the reason.
5. Write a note. The box says **Note (required)** or **Note (optional)**.
6. Press **Confirm**.

![Cash out of 35 with the reason Parking and fuel](../dnw_pos_cash_reason/static/description/01_till_ce.png)

The window works on a phone too.

**Confirm** stays off when the amount is not above zero, when a required note is empty, or when your shop wants a reason and none is picked.

If nothing on the list fits and your shop allows it, pick no reason and type a text. The money then goes to the suspense account.

## For the accountant: what is booked

Cash out of 35.00 with **Parking and fuel** and the note "Van to the market":

| Account | Debit | Credit |
|---|---|---|
| Fuel and Parking | 35.00 | |
| Cash account of the till | | 35.00 |

Without the module, or without a reason, the debit goes to **Bank Suspense Account**. The label reads like "Harbor Shop/00001-out-Parking and fuel: Van to the market".

For cash in, the cash account is debited and the account of the reason is credited.

No tax is booked. If you need the tax, record a vendor bill and agree with the shop how that cash is booked, so the expense is not counted twice.

### Bank drop

1. At the till: cash out 60.00 with **Bank drop**. Odoo debits **Cash on the Way to the Bank** and credits the till cash.
2. The bank statement later shows the deposit of 60.00.
3. Book that statement line to **Cash on the Way to the Bank** and match it with the drop, with the tool you normally use to match bank statements.

What stays open on the account is money that has left the till and is not yet at the bank.

Use the same idea for **Change money**: the till gets cash, and the withdrawal at the bank goes to the same account.

## Look at the moves

**Point of Sale > Reporting > Cash In and Out**, for POS administrators.

![List of cash moves with reason, shop and cashier](../dnw_pos_cash_reason/static/description/03_report_ce.png)

The filter **Without Reason** shows the moves where nobody picked a reason.

In the demo day the moves are: Bank drop -60, Parking and fuel -35, Change money +20 and +100, and a free text of -4. The total is 21. The pivot view shows one total per reason: Change money 120, and **None** for the free text.

## Questions and answers

**Why is a move on the suspense account although it has a reason?** The reason has no account or an account that is not allowed any more, it was archived or deleted, or it does not fit the shop or the direction. Correct the booking the usual way and check the reason.

**Can I pick any account?** No. Expense, income, equity and reconcilable current asset accounts only.

**Can a cashier now take money out?** No. The rights are the same as before.

**Why is an old move missing in the report?** Only moves recorded after the installation are listed.

**What if the till is offline?** The move is not recorded and Odoo shows an offline message. When the connection is back, look in **Cash In and Out** first, then enter the move again if it is missing.

**Who is the cashier in the report?** The Odoo user who was logged in, also with employee logins.
