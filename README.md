# SIC Smart Bank System — README

## Overview
A command-line banking system built for the Samsung Innovation Campus Chapter 2
graduation project. It covers registration/login, wallet operations (deposit,
withdraw, transfer), a 2D ATM availability grid, account settings, and admin
reports — using only Chapter 1&2 concepts.

## Data Structures Used

### 1. List of nested dictionaries — `USERS`
All users are stored as a **list**, where each element is a **dictionary**
representing one user:

```python
{
    "ID": 1001,
    "Password": "...",
    "Profile": {"Name": ..., "Phone": ..., "Email": ..., "Gender": ...,
                "Age": ..., "City": ...},
    "Account": {"Type": "Regular" | "VIP" | "Admin"},
    "Wallet": {"Balance": ...},
    "Settings": {},
    "Transactions": [ {...}, {...} ]
}
```

This nested-dictionary design (`dict` inside `dict` inside `list`) satisfies
the "nested dictionary for profile, wallet, settings, and transactions"
requirement, and keeps every user record self-contained.

### 2. Transactions — list of dictionaries + slicing
Each user's `Transactions` key holds a **list** of transaction dictionaries
(Deposit, Withdraw, Transfer In/Out). History lookups use sequence indexing
and slicing:

- `transactions[0]` → first transaction
- `transactions[-1]` → last transaction
- `transactions[-5:]` → last 5 transactions

### 3. Two-dimensional list — `ATM_STATUS`
ATM availability is stored as a **list of lists** (rows × columns), generated
with `random.randint(0, 1)`. It supports **jagged rows** (rows of different
lengths), and is printed with nested `for` loops showing row/column headers.
Admins can update a specific cell via `atm_status[row][col] = new_status`.

### 4. Dictionary methods
Used throughout instead of plain assignment:
- `dict.update()` — updating profile fields (city, phone, email, emergency contact)
- `dict.get()` — safely reading optional fields (e.g. emergency contact)
- `dict.pop()` — removing the emergency contact field
- `dict.keys()`, `dict.values()`, `dict.items()` — displaying the profile
- `dict.fromkeys()` — `ACCEPTED_CURRENCIES = dict.fromkeys(RATES.keys())`

### 5. Sets — user segmentation and analysis
`getUsers()` builds sets of user IDs:
- `active_users` — users with at least one transaction
- `vip_users` — users with Account Type "VIP"
- `transfer_users` — users who sent/received a transfer
- `failed_login_users` — a dictionary of ID → failed attempt count

`vipVsActiveAnalysis()` demonstrates set operations:
- **Union** (`|`), **Intersection** (`&`), **Difference** (`-`),
  **Symmetric Difference** (`^`)

Membership testing (`in` / `not in`) is used in `userSegmentReport()` to
check whether a given user ID belongs to a segment.

### 6. Duplicate detection
`findDuplicates()` walks the user list and tracks seen phone numbers/emails
in a helper list, flagging repeats — used both during registration (reject
duplicates) and in the admin duplicate-check report.

### 7. `copy.deepcopy` — settings snapshot / undo
Before any risky profile update (city, phone, email, emergency contact),
a full snapshot is taken:

```python
logged_user["Settings"]["LastSnapshot"] = copy.deepcopy(profile)
```

`deepcopy` (not a shallow copy) is used because `Profile` can contain nested
values, so the snapshot must be fully independent of the live dictionary.
Option `[9] Undo Last Change` in Settings restores the profile from this
snapshot.

### 8. Modules used
- `datetime` — timestamps every transaction (`Date/Time`)
- `random` — generates the initial ATM availability grid
- `json` — persists all user data to `data.json` (load/save on every change)
- `copy` — deep-copies the profile for the undo/snapshot feature

## Menu Flow
```
Home Page → Login / Register / Exit
   └─ Dashboard → Deposit, Withdraw, Transfer, Balance,
                  Transaction History, Reports (Admin only),
                  Branch/ATM Status, Settings, Exit
        └─ Settings → Change City/Phone/Email/Password,
                       Add/Remove Emergency Contact,
                       Show Profile, Manage Account Type (Admin only),
                       Undo Last Change
        └─ Reports (Admin) → Duplicate Check, Transaction Frequency,
                              User Segment Report, VIP vs Active Analysis,
                              All Users List
```

## Validation Rules
- All menus re-prompt on invalid input instead of crashing or exiting.
- Registration rejects empty fields, duplicate phone/email, and invalid
  phone length, age range, gender, or account type.
- Login allows a maximum of 3 attempts and records failed attempts.
- Deposits/withdrawals/transfers reject zero/negative amounts, unsupported
  currencies, and (for withdraw/transfer) insufficient balance.
- All amounts are converted and stored internally in **EGP** using:
  `1 USD = 30 EGP`, `1 SAR = 9 EGP`.

## Known Limitations
- Admin accounts cannot be created through registration; at least one user
  in `data.json` must already have `"Type": "Admin"` before running the
  program in order to access admin reports and ATM management.
- `data.json` must exist before the program starts, since `loadData()`
  does not create the file if it's missing.

## Persistence (Bonus)
User data is saved to and loaded from `data.json` after every state-changing
operation (`saveData()` / `loadData()`), satisfying the JSON persistence
bonus requirement.
