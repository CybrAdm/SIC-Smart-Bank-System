# SIC Smart Bank & Campus Services System

A command-line banking application built for the **Samsung Innovation Campus (SIC)**
Chapter 2 graduation project — *Python Programming Basics: Sequence Data Types*.

The system manages user accounts, wallet transactions, branch/ATM status, and
admin reports, using **only Chapter 2 concepts**: lists, tuples, dictionaries,
2D lists, nested dictionaries, sets, and sequence operations.

## Features

- 🔐 **Registration & Login** — unique auto-generated user ID, 3-attempt login limit, duplicate phone/email prevention
- 💰 **Wallet Operations** — deposit, withdraw, transfer between users in EGP, USD, or SAR
- 📜 **Transaction History** — first, last, and last-5 views via sequence slicing
- 🏧 **ATM/Branch Status** — role-aware 2D grid (regular users see a default 4×4 grid; admins can create custom-sized grids and update individual ATMs)
- ⚙️ **Account Settings** — update city, phone, email, password, and emergency contact, with a `deepcopy`-backed snapshot and undo
- 📊 **Admin Reports** — duplicate detection, transaction frequency, per-user transaction breakdown, user segmentation (active/VIP/failed-login/transfers) with set operations, and a full user list
- 💾 **JSON Persistence** — all data is saved to and loaded from `data.json` automatically (bonus requirement)

## Getting Started

### Prerequisites
- Python 3.8+

### Setup

```bash
git clone https://github.com/<your-username>/sic-smart-bank-system.git
cd sic-smart-bank-system
```

Make sure a `data.json` file exists in the project folder before running —
it must contain **at least 3 pre-created test users** (one of them with
`"Type": "Admin"` in the `Account` field, since admin accounts cannot be
created through registration and must be seeded manually).

### Run

```bash
python bank_system.py
```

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

Grid ownership is role-aware: `printATMStatus()` computes `is_admin` from the
user's account type and passes it to `generateATMStatus()` — a regular user
with no existing grid gets an automatic 4×4 default, while only an Admin is
prompted for custom dimensions. An Admin who finds a grid already created can
also choose to keep it or regenerate it with new dimensions. Admins can update
a specific cell via `atm_status[row][col] = new_status`.

### 4. Tuples
- `CURRENCY_RATES = (("EGP", 1), ("USD", 30), ("SAR", 9))` stores the fixed
  exchange-rate data as an immutable tuple of tuples, built into the `RATES`
  dict at startup.
- `getAmountAndCurrency()` returns the amount, currency, and converted EGP
  value together as a tuple: `return amount, currency, egpAmount`.

### 5. Dictionary methods
Used throughout instead of plain assignment:
- `dict.update()` — updating profile fields (city, phone, email, emergency contact)
- `dict.get()` — safely reading optional fields (e.g. emergency contact)
- `dict.pop()` — removing the emergency contact field
- `dict.keys()`, `dict.values()`, `dict.items()` — displaying the profile, and iterating users in `UserList()`
- `dict.fromkeys()` — `ACCEPTED_CURRENCIES = dict.fromkeys(RATES.keys())`

### 6. Sets — user segmentation and analysis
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

### 7. Duplicate detection & per-user reports
`findDuplicates()` walks the user list and tracks seen phone numbers/emails
in a helper list, flagging repeats — used both during registration (reject
duplicates) and in the admin duplicate-check report.

`userTransactionTypeReport()` looks up one user by ID and lists their unique
transaction types with counts (`set()` + `count()`), while `UserList()`
iterates every user's dictionary with `.items()` to print a clean ID-and-name
table of all registered users.

### 8. `copy.deepcopy` — settings snapshot / undo
Before any risky profile update (city, phone, email, emergency contact),
a full snapshot is taken:

```python
logged_user["Settings"]["LastSnapshot"] = copy.deepcopy(profile)
```

`deepcopy` (not a shallow copy) is used because `Profile` can contain nested
values, so the snapshot must be fully independent of the live dictionary.
Option `[9] Undo Last Change` in Settings restores the profile from this
snapshot.

### 9. Modules used
- `datetime` — timestamps every transaction (`Date/Time`)
- `random` — generates the ATM availability grid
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
                              Per-User Transaction Types, User Segment Report,
                              VIP vs Active Analysis, All Users List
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

## Project Structure

```
sic-smart-bank-system/
├── bank_system.py     # main application
├── data.json           # persisted user data (must exist before first run)
└── README.md
```

## Known Limitations
- Admin accounts cannot be created through registration; at least one user
  in `data.json` must already have `"Type": "Admin"` before running the
  program in order to access admin reports and ATM management.
- Automatic VIP upgrade (balance ≥ 10,000 EGP) is checked after a deposit or
  an incoming transfer, but not retroactively for balances already above the
  threshold when the account was created.
- `data.json` must exist before the program starts, since the app does not
  create the file automatically on first run.

## Persistence (Bonus)
User data is saved to and loaded from `data.json` after every state-changing
operation (`saveData()` / `loadData()`), satisfying the JSON persistence
bonus requirement.
