# SIC Smart Bank System

![Python](https://img.shields.io/badge/Python_3.8+-3776AB?style=flat-square&logo=python&logoColor=white)
![Interface](https://img.shields.io/badge/Interface-CLI-4D4D4D?style=flat-square)
![Dependencies](https://img.shields.io/badge/Dependencies-none-2EA043?style=flat-square)

A command-line banking system with accounts, multi-currency transactions, ATM management, and admin reports. It uses only the Python standard library.

Built as the Chapter 2 project for **Samsung Innovation Campus (SIC)**, which focuses on Python sequence data types.

<p align="center">
  <img src="docs/deposit.png" width="420" alt="Depositing money, with input validation" />
  <img src="docs/admin-reports.png" width="420" alt="Admin reports menu" />
</p>

## Features

- **Accounts:** registration with generated IDs, duplicate phone and email checks, and a limit of three login attempts
- **Transactions:** deposit, withdraw, and transfer in EGP, USD, or SAR
- **History:** first, last, and last five transactions
- **ATM status:** a grid of machines that admins can resize and update
- **Settings:** edit your profile, with undo for the last change
- **Admin reports:** duplicates, transaction frequency, user segments, and VIP activity
- **Storage:** every change is saved to `data.json`

## Getting started

```bash
git clone https://github.com/CybrAdm/SIC-Smart-Bank-System.git
cd SIC-Smart-Bank-System
python main.py
```

The repository includes a `data.json` file with demo users, which the program needs at start-up. User `1000` is an admin.

## Python concepts in use

| Concept | Where |
|---|---|
| Nested dictionaries | Each user's profile, wallet, settings, and transactions |
| Slicing | Transaction history, such as `transactions[-5:]` |
| 2D lists | The ATM grid, including rows of different lengths |
| Tuples | Fixed exchange rates |
| Sets | User segments, with union, intersection, and difference |
| `copy.deepcopy` | A snapshot of the profile that makes undo possible |

## Rules

- Amounts must be positive and in a supported currency.
- Withdrawals and transfers cannot exceed the balance.
- Balances are stored in EGP, using fixed rates of 1 USD = 30 EGP and 1 SAR = 9 EGP.
- Invalid input shows a clear message and asks again.

## Limitations

- Admin accounts cannot be created through registration.
- Passwords are stored as plain text, so use demo data only.

## Team

Adam Ahmed · Mai Elaraby · Seif El Dmerdash

## Project materials

The slides and architecture document are on [Google Drive](https://drive.google.com/drive/folders/1YQJhZpNLv5X5yW8byAtI9jog248g1d7V?usp=sharing).
