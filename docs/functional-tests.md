# POS Cash Reasons: functional tests

These tests show that the module does its job. Use a test database, never your real one.

## Before you start

1. Use a test company with a chart of accounts.
2. Install **POS Cash Reasons**.
3. "You" means a user who is POS **Administrator** and has Invoicing rights.
4. Create a shop **Harbor Shop** with a cash payment method that no other shop uses.
5. Create these accounts: **Cash on the Way to the Bank** (Current Assets, Allow Reconciliation), **Fuel and Parking**, **Shop Supplies** (Expenses), **Owner Contribution** (Equity).
6. Create the five reasons from the [user guide](user-guide.md). **Note Required** only on Parking and fuel.

**How to check a booking:** open **Point of Sale > Reporting > Cash In and Out** for the label, reason and amount. For the account, open the journal entry with that label in Accounting.

## Tests

### FT-CSH-01 Set up a reason
Requirements: CSH-01, CSH-06
- Steps: open **Cash Reasons**, press **New** and open the **Account** list. Search for your customer account, your bank account and the suspense account. Then choose Fuel and Parking and save.
- Expected: the first three are not offered. With Fuel and Parking the reason saves.

### FT-CSH-02 Open the till
Requirements: CSH-08
- Steps: open Harbor Shop with an opening amount of 500. Menu, **Cash In/Out**.
- Expected: for Cash Out: Bank drop, Parking and fuel, Shop supplies. For Cash In: Change money, Owner adds cash.

### FT-CSH-03 Note required
Requirements: CSH-09
- Steps: Cash Out, amount 35, tap Parking and fuel. Look at **Confirm**. Type "Van to the market".
- Expected: the box says **Note (required)** and **Confirm** is off until there is a note. Then **Confirm** works. Booking: 35.00 on Fuel and Parking.

### FT-CSH-04 Bank drop
Requirements: CSH-02, CSH-03
- Steps: Cash Out 60, Bank drop, no note, Confirm.
- Expected: label ends with "-out-Bank drop". Booking: 60.00 on Cash on the Way to the Bank.

### FT-CSH-05 Cash in
Requirements: CSH-02
- Steps: Cash In 100, Change money. Then Cash In 20, Change money.
- Expected: two moves, +100 and +20, both on Cash on the Way to the Bank.

### FT-CSH-06 Free text
Requirements: CSH-04
- Steps: Cash Out 4, no reason, text "free text".
- Expected: booked to Bank Suspense Account. In the report the reason is empty.

### FT-CSH-07 Report
Requirements: CSH-11, CSH-12
- Steps: open **Cash In and Out** after FT-CSH-03 to 06. Open the pivot view. Group the list by cashier.
- Expected: five moves, total 21. Pivot: Bank drop -60, Parking and fuel -35, Change money 120, None -4. The cashier is your name.

### FT-CSH-08 Free text off
Requirements: CSH-09
- Steps: in the settings of Harbor Shop untick **Cash moves without reason**. Reload the browser page of the till. Cash Out, amount 5, type a text. Look at **Confirm**. Tap Shop supplies. Then tick the setting again.
- Expected: **Confirm** is off with only a text, and on after tapping the reason.

### FT-CSH-09 Reason for one shop, archived reason
Requirements: CSH-01
- Steps: make a second shop. Set **Shops** of Shop supplies to it. Archive Owner adds cash. Reload the browser page of the Harbor Shop till.
- Expected: neither reason is shown. Set them back afterwards.

### FT-CSH-10 Closing the register
Requirements: CSH-10
- Steps: in a new session with opening 500: out 100 Bank drop, out 20 Parking and fuel, in 50 Change money, out 3 free text. Close the register.
- Expected: expected cash 427.00. Counting 427 gives no difference. Counting 422 gives a difference of -5 that is not in the report.

### FT-CSH-11 Rights
Requirements: CSH-07
- Steps: log in as a POS administrator without Invoicing rights. Open a reason, then open the till. Then log in as a POS user without Invoicing rights and open the till.
- Expected: the administrator can change the name but not the account, and has no **Cash In/Out** in the till menu. The POS user has no **Cash In/Out** and no Cash Reasons menu.

### FT-CSH-12 Offline
Requirements: CSH-04
- Steps: open the till. Turn off the network of the till device. Try to record a move with a reason. Turn the network on again. Look at the report, then record the move again.
- Expected: the first try shows an offline message and records nothing. The second try appears once in the report with its reason and account.
