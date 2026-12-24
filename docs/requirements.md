# POS Cash Reasons: requirements

Odoo 17, Community and Enterprise. Module `dnw_pos_cash_reason`.

## Background

A shop takes money out of the drawer to bring it to the bank or to buy small things. It also puts money in, for example change. In standard Odoo 17 the person at the till types a free text, and the money is booked to the suspense account. Later somebody sorts every line by hand.

**Goal:** the person at the till picks a reason, the money is booked to the right account at once, and the owner sees the moves by reason.

**Users:**
- The owner or manager sets up the reasons and reads the report.
- The person at the till records the moves. This is a user with Invoicing rights, as in standard Odoo 17.
- The accountant chooses the accounts and checks the books.

## Gap

| Need | Standard Odoo 17 | Module adds |
|---|---|---|
| Say why money moved | Free text | A list of reasons |
| Book to the right account | Always the suspense account | The account of the reason |
| See totals per reason | Free texts differ | A report by reason, shop, cashier and date |

## Requirements

The examples use a shop with a cash payment method, the reasons of the demo shop and a company with one currency.

**CSH-01 Reasons** (must). A reason has a name, a direction (Cash Out, Cash In, or Cash In and Out), an account, shops, **Note Required** and a company. No shops means all shops of the company. Reasons can be archived.
Accept: a reason for shop B is not sent to the till of shop A. An archived reason leaves the till after it loads its data again.

**CSH-02 Booking** (must). A move with a valid reason is booked to the account of the reason, posted and reconciled.
Accept: cash out 20 with Parking books 20 to the expense account. Cash in 50 with Change money books 50 to its account. An expense account with a default tax still gives two journal lines and no tax.

**CSH-03 Label** (must). The label holds the reason name and the note.
Accept: session, "out", then "Parking: station".

**CSH-04 Suspense account** (must). Without a reason, or with a reason that is not valid, the money goes to the suspense account as in standard Odoo. The server does not refuse such a move, so a till that still shows an old reason can record it.
Accept: no error and the suspense account for: no reason, wrong direction, wrong shop, another company, archived reason, deleted reason (the label keeps the name), reason without account, account that is not allowed any more.

**CSH-05 Amount** (must). A move with a reason needs an amount above zero.
Accept: 0 and -50 are refused and nothing is booked.

**CSH-06 Allowed accounts** (must). Expense, income, equity and reconcilable current asset accounts only.
Accept: customer, vendor, bank and cash, credit card, fixed and non-current asset, prepayment, liability, Current Year Earnings, off-balance, non-reconcilable current asset, suspense (also of an archived journal), deprecated, other company and other currency are refused. An account of the parent company works in a branch.

**CSH-07 Rights** (must). Who may record cash moves is unchanged. POS users read reasons of their companies. POS administrators manage them. Only a user with Invoicing rights and POS administrator rights sets or changes the account.
Accept: a POS user or POS administrator with no Invoicing rights cannot record a move. A POS administrator without Invoicing rights creates a reason but gets an error when setting the account, also through a default value. Duplicating a reason does not copy the account.

**CSH-08 Till** (must). The cash window shows the reasons that fit the shop and the chosen direction. The account is not sent to the till.
Accept: picking a reason marks it, picking it again removes the mark, and switching Cash In and Cash Out removes it too.

**CSH-09 Note and free text** (must). **Note Required** makes the note mandatory. When a shop does not allow cash moves without reason, **Confirm** stays off until a reason is picked. A direction without reasons works as in standard Odoo. Both rules are checked on the till screen only.
Accept: with free text off, an amount and a text are not enough. Picking a reason turns **Confirm** on.

**CSH-10 Closing** (must). Cash moves give no false difference at closing.
Accept: opening 500, out 100, out 20, in 50, out 3 gives an expected amount of 427. Counting 427 gives difference 0. Counting 422 gives one difference line of -5, which is not in the report.

**CSH-11 Report** (must). POS administrators see the cash moves as list and pivot, with filters Cash In, Cash Out and Date and grouping by reason, shop, cashier and date. They can read the journal entries of these moves and cannot change them.
Accept: out 20, out 5 and in 50 give Parking -25 and Change money 50.

**CSH-12 Cashier** (should). The Odoo user who recorded the move is shown. Odoo 17 does not store the employee on a cash move.
Accept: with employee logins installed, the report shows the user and the reason still books to its account.

## Out of scope and known limits

- Tax on purchases paid from the drawer. Use a vendor bill.
- The bank side of a bank drop.
- A limit on amounts, or approval of a move.
- Changing who may record cash moves.
- Moves recorded before the installation.
- Other Odoo versions.
- Recording a move while the till is offline.
- **Note Required** and the free text setting on the server.
