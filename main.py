import json
import datetime
import random
import copy


def loadData():
    with open("data.json", "r") as file:
        data = json.load(file)
    print("\n--DATA LOADED SUCCESSFULLY--\n")
    return data


def saveData(data, msg=True):
    with open("data.json", "w") as file:
        json.dump(data, file, indent=4)
    if msg == True:
        print("\n--DATA SAVED SUCCESSFULLY--\n")


USERS = loadData()
CURRENCY_RATES = (("EGP", 1), ("USD", 30), ("SAR", 9))
RATES = dict(CURRENCY_RATES)
ACCEPTED_CURRENCIES = dict.fromkeys(RATES.keys())
VIP_MIN_BALANCE = 10000
DEFAULT_ATM_ROWS = 4
DEFAULT_ATM_COLS = 4


def homePage(users):
    while True:

        print("=" * 50)
        print("           SIC SMART BANK SYSTEM")
        print("=" * 50)
        print("\nIf you already have an account, enter: login")
        print("If you do not have an account, enter: register")
        print("To close the system, enter: exit\n")

        choice = input("> ").strip().lower()

        if choice == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if choice not in ["login", "register", "exit"]:
            print("\n[ERROR] Invalid choice. Please enter login, register, or exit.\n")
            continue

        if choice == "login":
            logged_user = login(users)
            if logged_user is not None:
                return logged_user
            continue

        elif choice == "register":
            register(users)
            continue

        elif choice == "exit":
            print("\nThank you for using SIC Smart Bank. Goodbye!\n")
            return "EXIT"


def generateUserID(users):
    new_id = 1000
    for user in users:
        if user["ID"] >= new_id:
            new_id = user["ID"] + 1
    is_unique = False
    while is_unique == False:
        id_found = False
        for user in users:
            if user["ID"] == new_id:
                id_found = True
        if id_found == True:
            new_id = new_id + 1
        else:
            is_unique = True
    return new_id


def phoneExists(phone, users):
    for user in users:
        if user["Profile"]["Phone"] == phone:
            return True
    return False


def emailExists(email, users):
    for user in users:
        if user["Profile"]["Email"].lower() == email.lower():
            return True
    return False


def register(users):
    print("\n" + "-" * 45)
    print("              CREATE NEW ACCOUNT")
    print("-" * 45)

    while True:
        name = input("Enter your name: ").strip()
        if name == "":
            print("\n[ERROR] Name cannot be empty.\n")
        else:
            break

    while True:
        phone = input("Enter your phone number: ").strip()
        if phone == "":
            print("\n[ERROR] Phone number cannot be empty.\n")
        elif not phone.isdigit():
            print("\n[ERROR] Phone number must contain digits only.\n")
        elif phoneExists(phone, users):
            print("\n[ERROR] This phone number is already registered.\n")
        elif len(phone) != 11:
            print("\n[ERROR] Phone number must be exactly 11 digits.\n")
        else:
            break

    while True:
        email = input("Enter your email: ").strip().lower()
        if email == "":
            print("\n[ERROR] Email cannot be empty.\n")
        elif "@" not in email:
            print("\n[ERROR] Please enter a valid email address.\n")
        elif emailExists(email, users):
            print("\n[ERROR] This email is already registered.\n")
        else:
            break

    while True:
        password = input("Enter your password: ").strip()
        if password == "":
            print("\n[ERROR] Password cannot be empty.\n")
        elif len(password) < 8:
            print("\n[ERROR] Password must be at least 8 characters long.\n")
        else:
            break

    while True:
        gender = input("Enter your gender (Male/Female): ").strip().capitalize()
        if gender == "":
            print("\n[ERROR] Gender cannot be empty.\n")
        elif gender not in ["Male", "Female"]:
            print("\n[ERROR] Please enter Male or Female.\n")
        else:
            break

    while True:
        age = input("Enter your age: ").strip()
        if age == "":
            print("\n[ERROR] Age cannot be empty.\n")
        elif not age.isdigit():
            print("\n[ERROR] Age must be a number.\n")
        else:
            age = int(age)
            if age < 18:
                print("\n[ERROR] Age must be 18 or greater than 18.\n")
            elif age > 100:
                print("\n[ERROR] Age must be 100 or less.\n")
            else:
                break

    while True:
        city = input("Enter your city: ").strip()
        if city == "":
            print("\n[ERROR] City cannot be empty.\n")
        else:
            break

    while True:
        account_type = input("Enter account type (Regular/VIP): ").strip().capitalize()
        if account_type == "":
            print("\n[ERROR] Account type cannot be empty.\n")
        elif account_type not in ["Regular", "Vip"]:
            print("\n[ERROR] Please enter Regular or VIP.\n")
        else:
            if account_type == "Vip":
                account_type = "VIP"
            break

    user_id = generateUserID(users)

    new_user = {
        "ID": user_id,
        "Password": password,
        "Profile": {
            "Name": name,
            "Phone": phone,
            "Email": email,
            "Gender": gender,
            "Age": age,
            "City": city,
        },
        "Account": {"Type": account_type},
        "Wallet": {"Balance": 0},
        "Settings": {},
        "Transactions": [],
    }

    users.append(new_user)
    saveData(users, msg=False)

    print("\n" + "=" * 45)
    print("          REGISTRATION SUCCESSFUL")
    print("=" * 45)
    print(f"Your User ID is: {user_id}")
    print("Please remember your ID and password.")
    print("=" * 45 + "\n")

    return new_user


FAILED_LOGINS = []


def recordFailedLogin(user_id):
    found_entry = False
    for entry in FAILED_LOGINS:
        if entry["ID"] == user_id:
            entry["Attempts"] = entry["Attempts"] + 1
            found_entry = True
    if found_entry == False:
        FAILED_LOGINS.append({"ID": user_id, "Attempts": 1})


def login(users):
    max_attempts = 3

    print("\n" + "-" * 45)
    print("                   LOGIN")
    print("-" * 45)

    attempt = 1
    while attempt <= max_attempts:
        print(f"\nLogin attempt {attempt} of {max_attempts}")

        user_id_input = input("Enter your User ID: ").strip()

        if user_id_input == "":
            print("\n[ERROR] User ID cannot be empty.\n")
            continue

        if not user_id_input.isdigit():
            print("\n[ERROR] User ID must be a number.\n")
            continue

        user_id = int(user_id_input)

        password = input("Enter your password: ").strip()

        if password == "":
            print("\n[ERROR] Password cannot be empty.\n")
            continue

        found_user = None
        for user in users:
            if user["ID"] == user_id:
                found_user = user

        if found_user is not None:
            if found_user["Password"] == password:
                print("\n" + "=" * 45)
                print(f"     Welcome back, {found_user['Profile']['Name']}!")
                print("=" * 45 + "\n")
                return found_user

        print("\n[ERROR] Invalid User ID or password.\n")
        recordFailedLogin(user_id)
        attempt += 1

    print("\n" + "=" * 45)
    print("               LOGIN FAILED")
    print("        Maximum attempts reached.")
    print("=" * 45 + "\n")

    return None


def dashboard(logged_user, all_users):
    while True:
        print("-" * 30)
        print("           DASHBOARD")
        print("-" * 30)
        print("[1] Deposit")
        print("[2] Withdraw")
        print("[3] Transfer")
        print("[4] Show Balance")
        print("[5] Transaction History")
        print("[6] Reports")
        print("[7] Branch/ATM status")
        print("[8] Settings")
        print("[0] Exit")

        choiceInput = input("\nEnter your choice (0-8): ").strip()

        if choiceInput == "":
            print("\n[ERROR] Choice cannot be empty.\n")
            continue

        if not choiceInput.isdigit():
            print("\n[ERROR] Invalid choice. Please enter numbers only.\n")
            continue

        choice = int(choiceInput)

        if choice not in [0, 1, 2, 3, 4, 5, 6, 7, 8]:
            print("\n[ERROR] Invalid choice. Please enter a value between (0-8).\n")
            continue

        if choice == 1:
            deposit(logged_user, all_users)

        if choice == 2:
            withdraw(logged_user, all_users)

        if choice == 3:
            transfer(logged_user, all_users)

        if choice == 4:
            showBalance(logged_user)

        if choice == 5:
            transactionHistory(logged_user)

        if choice == 6:
            if logged_user["Account"]["Type"] == "Admin":
                reportsPage(all_users)
            else:
                print("\n[ERROR] Access denied! Admins only.\n")

        if choice == 7:
            printATMStatus(logged_user, ATM_STATUS)

        if choice == 8:
            settings(logged_user, all_users)

        if choice == 0:
            print("\nLogging out...\n")
            return


def isValidAmount(value):
    parts = value.split(".")

    if len(parts) == 1:
        return parts[0].isdigit()

    if len(parts) == 2:
        return parts[0].isdigit() and parts[1].isdigit()

    return False


def getAmountAndCurrency():
    while True:
        amountInput = input(
            "Enter amount & currency (For example: 20 USD, '-1' to exit): "
        ).strip()

        if amountInput == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if amountInput == "-1":
            return None, None, None

        parts = amountInput.split()

        if len(parts) != 2:
            print(
                "\n[ERROR] Please enter amount and currency separated by a space, example: 20 USD\n"
            )
            continue

        amountPart, currency = parts[0], parts[1].upper()

        if not isValidAmount(amountPart):
            print(
                "\n[ERROR] Invalid amount. Please enter numbers only (For example: 20 or 20.5).\n"
            )
            continue

        amount = float(amountPart)

        if amount <= 0:
            print("\n[ERROR] Amount must be greater than zero.\n")
            continue

        if currency not in ACCEPTED_CURRENCIES:
            print(
                "\n[ERROR] Unsupported currency. Accepted currencies are EGP, USD, and SAR only.\n"
            )
            continue

        egpAmount = amount * RATES[currency]
        return amount, currency, egpAmount


def checkVIPUpgrade(user):
    if (
        user["Account"]["Type"] == "Regular"
        and user["Wallet"]["Balance"] >= VIP_MIN_BALANCE
    ):
        user["Account"]["Type"] = "VIP"
        return True
    return False


def deposit(logged_user, all_users):
    print("\n" + "-" * 45)
    print("                 DEPOSIT")
    print("-" * 45)

    while True:
        amount, currency, egpAmount = getAmountAndCurrency()

        if amount is None:
            print("\nDeposit cancelled. Returning to dashboard...\n")
            return

        logged_user["Wallet"]["Balance"] += egpAmount

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        logged_user["Transactions"].append(
            {
                "Type": "Deposit",
                "Amount": amount,
                "Currency": currency,
                "EGP Amount": egpAmount,
                "Date/Time": now,
            }
        )

        upgraded = checkVIPUpgrade(logged_user)

        saveData(all_users, msg=False)

        print("\n" + "=" * 45)
        print(
            f"  DEPOSIT SUCCESSFUL: {round(amount, 2)} {currency} added to your wallet"
        )
        print(f"  New Balance: {round(logged_user['Wallet']['Balance'], 2)} EGP")
        print("=" * 45 + "\n")

        if upgraded:
            print("\n" + "*" * 45)
            print("  CONGRATULATIONS! Your account has been")
            print("  upgraded to VIP status!")
            print("*" * 45 + "\n")

        break


def withdraw(logged_user, all_users):
    print("\n" + "-" * 45)
    print("                WITHDRAW")
    print("-" * 45)

    while True:
        amount, currency, egpAmount = getAmountAndCurrency()

        if amount is None:
            print("\nWithdraw cancelled. Returning to dashboard...\n")
            return

        if egpAmount > logged_user["Wallet"]["Balance"]:
            print("\n[ERROR] Insufficient balance. Please enter a valid amount.\n")
            continue

        logged_user["Wallet"]["Balance"] -= egpAmount

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        logged_user["Transactions"].append(
            {
                "Type": "Withdraw",
                "Amount": amount,
                "Currency": currency,
                "EGP Amount": egpAmount,
                "Date/Time": now,
            }
        )

        saveData(all_users, msg=False)

        print("\n" + "=" * 45)
        print(
            f"  WITHDRAW SUCCESSFUL: {round(amount, 2)} {currency} withdrawn from your wallet"
        )
        print(f"  New Balance: {round(logged_user['Wallet']['Balance'], 2)} EGP")
        print("=" * 45 + "\n")
        break


def transfer(logged_user, all_users):
    print("\n" + "-" * 45)
    print("                 TRANSFER")
    print("-" * 45)

    # Checking receiver
    while True:
        receiverIDInput = input("Enter receiver ID (enter '-1' to cancel): ").strip()

        if receiverIDInput == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if receiverIDInput == "-1":
            print("\nTransfer cancelled. Returning to dashboard...\n")
            return

        if not receiverIDInput.isdigit():
            print("\n[ERROR] Invalid input. Please enter numbers only.\n")
            continue

        receiverID = int(receiverIDInput)

        if receiverID == logged_user["ID"]:
            print("\n[ERROR] You cannot transfer to your own account.\n")
            continue

        receiverFound = False
        for user in all_users:
            if user["ID"] == receiverID:
                receiverFound = True
                receiverUser = user
                break

        if not receiverFound:
            print("\n[ERROR] Transfer failed. Receiver account not found.\n")
            return

        break

    print(f"\nReceiver found: {receiverUser['Profile']['Name']}")

    # After checking the receiver, get the amount and validate it
    while True:
        amount, currency, egpAmount = getAmountAndCurrency()

        if amount is None:
            print("\nTransfer cancelled. Returning to dashboard...\n")
            return

        if egpAmount > logged_user["Wallet"]["Balance"]:
            print("\n[ERROR] Insufficient balance. Please enter a valid amount.\n")
            continue

        logged_user["Wallet"]["Balance"] -= egpAmount
        receiverUser["Wallet"]["Balance"] += egpAmount

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        logged_user["Transactions"].append(
            {
                "Type": "Transfer Out",
                "Amount": amount,
                "Currency": currency,
                "EGP Amount": egpAmount,
                "Date/Time": now,
                "ToID": receiverUser["ID"],
            }
        )

        receiverUser["Transactions"].append(
            {
                "Type": "Transfer In",
                "Amount": amount,
                "Currency": currency,
                "EGP Amount": egpAmount,
                "Date/Time": now,
                "FromID": logged_user["ID"],
            }
        )

        checkVIPUpgrade(receiverUser)

        saveData(all_users, msg=False)

        print("\n" + "=" * 45)
        print(
            f"  TRANSFER SUCCESSFUL: {round(amount, 2)} {currency} sent to {receiverUser['Profile']['Name']}"
        )
        print("=" * 45 + "\n")

        break


def showBalance(logged_user):
    balance = logged_user["Wallet"]["Balance"]
    print(f"\nCurrent Balance: {round(balance, 2)} EGP\n")


def transactionHistory(logged_user):
    print("\n" + "-" * 45)
    print("            TRANSACTION HISTORY")
    print("-" * 45)

    transactions = logged_user["Transactions"]

    if len(transactions) == 0:
        print("\nYou have no transactions yet.\n")
        print("-" * 45 + "\n")
        return

    print("\nFirst Transaction:")
    print(json.dumps(transactions[0], indent=4))

    print("\nLast Transaction:")
    print(json.dumps(transactions[-1], indent=4))

    print("\nLast 5 Transactions:")
    print(json.dumps(transactions[-5:], indent=4))

    print("-" * 45 + "\n")


def reportsPage(all_users):
    while True:
        print("\n" + "*" * 16 + " Admin Reports " + "*" * 16)
        print("[1] Duplicate Phone/Email Check")
        print("[2] Transaction Frequency Report")
        print("[3] Search User Transactions")
        print("[4] User Segment Report")
        print("[5] VIP vs Active Users Analysis")
        print("[6] All Users List")
        print("[0] Exit")

        choiceInput = input("\nEnter your choice (0-5): ").strip()

        if choiceInput == "":
            print("\n[ERROR] Choice cannot be empty.\n")
            continue

        if not choiceInput.isdigit():
            print("\n[ERROR] Invalid choice. Please enter numbers only.\n")
            continue

        choice = int(choiceInput)

        if choice == 1:
            duplicateCheckReport(all_users)
        elif choice == 2:
            transactionFrequencyReport(all_users)
        elif choice == 3:
            userTransactionTypeReport(all_users)
        elif choice == 4:
            userSegmentReport(all_users)
        elif choice == 5:
            vipVsActiveAnalysis(all_users)
        elif choice == 6:
            UserList(all_users)
        elif choice == 0:
            print("\nReturning to dashboard...\n")
            break
        else:
            print("\n[ERROR] Invalid choice. Please enter a value between (0-6).\n")


def findDuplicates(all_users, field):
    seen = []
    duplicates = []
    for user in all_users:
        value = user["Profile"][field]
        if field == "Email":
            value = value.lower()
        if value in seen:
            if value not in duplicates:
                duplicates.append(value)
        else:
            seen.append(value)
    return duplicates


def duplicateCheckReport(all_users):
    print("\n" + "-" * 45)
    print("        DUPLICATE PHONE/EMAIL CHECK")
    print("-" * 45)

    duplicatePhones = findDuplicates(all_users, "Phone")
    duplicateEmails = findDuplicates(all_users, "Email")

    if len(duplicatePhones) == 0:
        print("\nNo duplicate phone numbers found.")
    else:
        print("\nDuplicate phone numbers found:")
        for phone in duplicatePhones:
            print(f"  - {phone}")

    if len(duplicateEmails) == 0:
        print("\nNo duplicate emails found.")
    else:
        print("\nDuplicate emails found:")
        for email in duplicateEmails:
            print(f"  - {email}")

    print("\n" + "-" * 45 + "\n")


def transactionFrequencyReport(all_users):
    print("\n" + "-" * 45)
    print("        TRANSACTION FREQUENCY REPORT")
    print("-" * 45)

    types = []

    for user in all_users:
        for t in user["Transactions"]:
            types.append(t["Type"])

    if len(types) == 0:
        print("\nNo transactions recorded yet.")
    else:
        unique = set(types)
        print()
        for u in unique:
            print(f"{u}: {types.count(u)}")

    print("\n" + "-" * 45 + "\n")


def userTransactionTypeReport(all_users):
    while True:
        userIDInput = input(
            "Enter User ID to check transaction types (Enter '-1' to cancel): "
        ).strip()

        if userIDInput == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if userIDInput == "-1":
            print("\nCancelled. Returning to reports menu...\n")
            return

        if not userIDInput.isdigit():
            print("\n[ERROR] User ID must be a number.\n")
            continue

        userID = int(userIDInput)

        foundUser = None
        for user in all_users:
            if user["ID"] == userID:
                foundUser = user
                break

        if foundUser is None:
            print("\n[ERROR] User not found.\n")
            continue

        types = []
        for t in foundUser["Transactions"]:
            types.append(t["Type"])

        print(
            f"\n--- Transaction Types for User {foundUser['ID']} ({foundUser['Profile']['Name']}) ---"
        )

        if len(types) == 0:
            print("This user has no transactions yet.")
        else:
            unique = set(types)
            for u in unique:
                print(f"{u}: {types.count(u)}")

        print("-" * 45 + "\n")
        return


def getUsers(all_users):
    active_users = set()
    vip_users = set()
    failed_users = {}
    transfer_users = set()

    for user in all_users:
        if len(user["Transactions"]) > 0:
            active_users.add(user["ID"])
        if user["Account"]["Type"] == "VIP":
            vip_users.add(user["ID"])
        for t in user["Transactions"]:
            if t["Type"] == "Transfer Out" or t["Type"] == "Transfer In":
                transfer_users.add(user["ID"])

    for f in FAILED_LOGINS:
        failed_users[f["ID"]] = f["Attempts"]

    return active_users, vip_users, failed_users, transfer_users


def userSegmentReport(all_users):
    print("\n" + "-" * 45)
    print("           USER SEGMENT REPORT")
    print("-" * 45 + "\n")

    active_users, vip_users, failed_login_users, transfer_users = getUsers(all_users)

    if len(active_users) == 0:
        print("Active users: None")
    else:
        print(f"Active users: {active_users}")

    if len(vip_users) == 0:
        print("VIP users: None")
    else:
        print(f"VIP users: {vip_users}")

    if len(failed_login_users) == 0:
        print("Failed login users: None")
    else:
        print("Failed login users:")
        for user_id, attempts in failed_login_users.items():
            print(f"  - User {user_id}: {attempts} failed attempt(s)")

    if len(transfer_users) == 0:
        print("Users with transfers: None")
    else:
        print(f"Users with transfers: {transfer_users}")

    while True:
        print("\nWould you like to membership test?")
        print("[1] Yes")
        print("[0] No")

        choiceInput = input("\nEnter your choice (0/1): ").strip()

        if choiceInput == "":
            print("\n[ERROR] Choice cannot be empty.\n")
            continue

        if not choiceInput.isdigit():
            print("\n[ERROR] Invalid choice. Please enter numbers only.\n")
            continue

        choice = int(choiceInput)

        if choice == 0:
            print("\nReturning to Admin Reports Menu...\n")
            return

        if choice != 1:
            print("\n[ERROR] Invalid choice. Please enter 0 or 1.\n")
            continue

        print("\n--- Membership Test ---")

        userIDInput = input(
            "Enter a User ID to check segment (Enter '-1' to cancel): "
        ).strip()

        if userIDInput == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if userIDInput == "-1":
            print("\nMembership test cancelled!")
            continue

        if not userIDInput.isdigit():
            print("\n[ERROR] Invalid input. Please enter numbers only.\n")
            continue

        userID = int(userIDInput)

        print()
        if userID in active_users:
            print(f"User {userID} is Active.")
        else:
            print(f"User {userID} is not Active.")

        if userID in vip_users:
            print(f"User {userID} is VIP.")
        else:
            print(f"User {userID} is not VIP.")

        if userID in failed_login_users:
            print(
                f"User {userID} has failed login {failed_login_users[userID]} time(s)."
            )
        else:
            print(f"User {userID} has no failed login attempts.")

        if userID in transfer_users:
            print(f"User {userID} has made transfers.")
        else:
            print(f"User {userID} has not made transfers.")


def vipVsActiveAnalysis(all_users):
    print("\n" + "-" * 45)
    print("        VIP VS ACTIVE USERS ANALYSIS")
    print("-" * 45)

    active_users, vip_users, _, _ = getUsers(all_users)

    union = active_users | vip_users
    intersection = active_users & vip_users
    difference = active_users - vip_users
    symmDifference = active_users ^ vip_users

    if len(active_users) == 0:
        print("Active users: None")
    else:
        print(f"Active users: {active_users}")

    if len(vip_users) == 0:
        print("VIP users: None")
    else:
        print(f"VIP users: {vip_users}")

    if len(intersection) == 0:
        print("Active VIP users: None")
    else:
        print(f"Active VIP users: {intersection}")

    if len(difference) == 0:
        print("Active but not VIP: None")
    else:
        print(f"Active but not VIP: {difference}")

    if len(union) == 0:
        print("All users (union): None")
    else:
        print(f"All users (union): {union}")

    if len(symmDifference) == 0:
        print("Symmetric difference: None")
    else:
        print(f"Symmetric difference: {symmDifference}")

    print("\n" + "-" * 45 + "\n")


def UserList(all_users):
    print("\n" + "-" * 45)
    print("          ALL USERS (ID & NAME)")
    print("-" * 45 + "\n")

    for user in all_users:
        for key, value in user.items():
            if key == "ID":
                userID = value
            if key == "Profile":
                userName = value.get("Name")

        print(f"ID: {userID}  |  Name: {userName}")

    print("\n" + "-" * 45 + "\n")


def getMatrixDimension(label):
    while True:
        dimensionInput = input(f"Enter number of {label} (For example: 4): ").strip()

        if dimensionInput == "":
            print(f"\n[ERROR] Number of {label} cannot be empty.\n")
            continue

        if not dimensionInput.isdigit():
            print(f"\n[ERROR] Number of {label} must be a number.\n")
            continue

        dimension = int(dimensionInput)

        if dimension <= 0:
            print(f"\n[ERROR] Number of {label} must be greater than zero.\n")
            continue

        if dimension > 20:
            print(f"\n[ERROR] Number of {label} must be 20 or less.\n")
            continue

        return dimension


# Seif Changed row_index and column_index to "_"
# They weren't even accessed, so "_" is a better option.
def generateATMStatus(is_admin):
    if is_admin:
        print("\n" + "-" * 45)
        print("           CREATE ATM STATUS GRID")
        print("-" * 45)

        rows = getMatrixDimension("rows")
        cols = 4

    else:
        print("\nNo ATM grid has been created yet.")
        print(f"Generating a default {DEFAULT_ATM_ROWS}x{DEFAULT_ATM_COLS} grid.\n")

        rows = DEFAULT_ATM_ROWS
        cols = DEFAULT_ATM_COLS

    grid = []
    for _ in range(rows):
        row = []
        for _ in range(cols):
            row.append(random.randint(0, 1))
        grid.append(row)
    return grid


ATM_STATUS = None


def printATMStatus(logged_user, atm_status):
    global ATM_STATUS

    is_admin = logged_user["Account"]["Type"] == "Admin"

    if atm_status is None:
        atm_status = generateATMStatus(is_admin)
        ATM_STATUS = atm_status

    elif is_admin:
        while True:
            print("\nAn ATM grid already exists.")
            print("[1] Show current grid")
            print("[2] Create a new grid with different dimensions")

            choiceInput = input("\nEnter your choice (1/2): ").strip()

            if choiceInput == "":
                print("\n[ERROR] Choice cannot be empty.\n")
                continue

            if choiceInput not in ["1", "2"]:
                print("\n[ERROR] Please enter 1 or 2.\n")
                continue

            if choiceInput == "1":
                break

            if choiceInput == "2":
                atm_status = generateATMStatus(is_admin)
                ATM_STATUS = atm_status
                break

    print("\n" + "-" * 45)
    print("            ATM AVAILABILITY")
    print("-" * 45)

    max_columns = len(atm_status[0])

    header = "       "
    for column_index in range(max_columns):
        header += f"C{column_index}  "
    print(header)

    row_index = 0
    for row in atm_status:
        line = f"Row {row_index}   "
        for status in row:
            line += f"{status}   "
        print(line)
        row_index += 1

    available = 0
    out_of_service = 0

    for row in atm_status:
        available += row.count(1)
        out_of_service += row.count(0)

    print("-" * 45)
    print("[1] Available   [0] Out of Service")
    print("Available ATMs:", available)
    print("Out of service:", out_of_service)
    print("-" * 45 + "\n")

    if not is_admin:
        return

    while True:
        print("Would you like to update an ATM?")
        print("[1] Yes")
        print("[0] No")

        choiceInput = input("\nEnter your choice (0/1): ").strip()

        if choiceInput == "":
            print("\n[ERROR] Choice cannot be empty.\n")
            continue

        if not choiceInput.isdigit():
            print("\n[ERROR] Invalid choice. Please enter numbers only.\n")
            continue

        choice = int(choiceInput)

        if choice == 0:
            print("\nReturning to dashboard...\n")
            return

        elif choice == 1:
            updateATMStatus(atm_status)
            return

        else:
            print("\n[ERROR] Invalid choice. Please enter 0 or 1.\n")


def updateATMStatus(atm_status):
    while True:
        rowInput = input("Enter row number ('-1' to cancel): ").strip()

        if rowInput == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if rowInput == "-1":
            print("\nUpdate cancelled. Returning to dashboard...\n")
            return

        if not rowInput.isdigit():
            print("\n[ERROR] Row must be a number.\n")
            continue

        row = int(rowInput)

        if row < 0 or row >= len(atm_status):
            print(f"\n[ERROR] Row must be between 0 and {len(atm_status) - 1}.\n")
            continue

        break

    while True:
        colInput = input("Enter column number (enter '-1' to cancel): ").strip()

        if colInput == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if colInput == "-1":
            print("\nUpdate cancelled. Returning to dashboard...\n")
            return

        if not colInput.isdigit():
            print("\n[ERROR] Column must be a number.\n")
            continue

        col = int(colInput)

        if col < 0 or col >= len(atm_status[row]):
            print(
                f"\n[ERROR] Column must be between 0 and {len(atm_status[row]) - 1} for this row.\n"
            )
            continue

        break

    while True:
        statusInput = input(
            "Enter new status (1 = Available, 0 = Out of Service): "
        ).strip()

        if statusInput == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if statusInput not in ["0", "1"]:
            print("\n[ERROR] Status must be 0 or 1.\n")
            continue

        newStatus = int(statusInput)

        if newStatus == atm_status[row][col]:
            print(f"\n[ERROR] ATM at Row {row}, Col {col} already has this status.\n")
            continue

        break

    atm_status[row][col] = newStatus

    print("\n" + "=" * 45)
    print(f"  ATM at Row {row}, Col {col} updated successfully!")
    print("=" * 45 + "\n")


def settings(logged_user, all_users):
    profile = logged_user["Profile"]
    # Snapshot is going to use deepcopy to save the original profile dictionary before changes.
    # We used deepcopy specifically, so it can be used as an independent Backup in the memory
    # that won't be affected by the current change. The snapshot is stored inside the user's
    # Settings dictionary (and saved to JSON) so it persists even after logging out or restarting.

    while True:
        print("\n" + "-" * 30)
        print("           SETTINGS")
        print("-" * 30)
        print("[1] Change City")
        print("[2] Change Phone")
        print("[3] Change Email")
        print("[4] Change Password")
        print("[5] Add Emergency Contact")
        print("[6] Remove Emergency Contact")
        print("[7] Show Profile")
        print("[8] Manage Account Type")
        print("[9] Undo Last Change")
        print("[0] Back")

        choiceInput = input("\nEnter your choice (0-9): ").strip()

        if choiceInput == "":
            print("\n[ERROR] Choice cannot be empty.\n")
            continue

        if not choiceInput.isdigit():
            print("\n[ERROR] Invalid choice. Please enter numbers only.\n")
            continue

        choice = int(choiceInput)

        if choice not in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]:
            print("\n[ERROR] Invalid choice. Please enter a value between (0-9).\n")
            continue

        if choice == 0:
            print("\nReturning to dashboard...\n")
            return

        # any(), all(), isalpha() and isspace() have been used for code simplicity and wider scope for input validation.
        if choice == 1:
            while True:
                city = input("Enter new city (or B to go back): ").strip()
                if city.lower() == "b":
                    print("\nReturning to settings menu...\n")
                    break
                if not city:
                    print("\n[ERROR] City cannot be empty.\n")
                    continue
                if not all(
                    char.isalpha() or char.isspace() or char in "-'." for char in city
                ):
                    print("\n[ERROR] Invalid city name.\n")
                    continue

                logged_user["Settings"]["LastSnapshot"] = copy.deepcopy(profile)
                print("\nSnapshot saved. You can undo this change using option [9].\n")

                oldCity = profile["City"]
                profile.update({"City": city})
                saveData(all_users, msg=False)

                print("\n" + "=" * 45)
                print(f"  CITY UPDATED SUCCESSFULLY")
                print(f"  Old city: {oldCity}")
                print(f"  New city: {logged_user['Profile']['City']}")
                print("=" * 45 + "\n")

                break

        elif choice == 2:
            while True:
                phone = input("Enter new phone (or B to go back): ").strip()
                if phone.lower() == "b":
                    print("\nReturning to settings menu...\n")
                    break
                if not phone.isdigit() or len(phone) != 11:
                    print("\n[ERROR] Invalid phone number.\n")
                    continue
                if any(
                    user is not logged_user
                    and user["Profile"].get("Phone", "") == phone
                    for user in all_users
                ):
                    print("\n[ERROR] Phone number is already registered.\n")
                    continue

                logged_user["Settings"]["LastSnapshot"] = copy.deepcopy(profile)
                print("\nSnapshot saved. You can undo this change using option [9].\n")

                oldPhone = profile["Phone"]
                profile.update({"Phone": phone})
                saveData(all_users, msg=False)

                print("\n" + "=" * 45)
                print(f"  PHONE UPDATED SUCCESSFULLY")
                print(f"  Old phone: {oldPhone}")
                print(f"  New phone: {logged_user['Profile']['Phone']}")
                print("=" * 45 + "\n")

                break

        elif choice == 3:
            while True:
                email = input("Enter new email (or B to go back): ").strip().lower()
                if email == "b":
                    print("\nReturning to settings menu...\n")
                    break
                if (
                    not email
                    or email.count("@") != 1
                    or email.startswith("@")
                    or email.endswith("@")
                    or "." not in email.split("@", 1)[1]
                ):
                    print("\n[ERROR] Invalid email address.\n")
                    continue

                if any(
                    user is not logged_user
                    and user["Profile"].get("Email", "").lower() == email
                    for user in all_users
                ):
                    print("\n[ERROR] Email is already registered.\n")
                    continue

                logged_user["Settings"]["LastSnapshot"] = copy.deepcopy(profile)
                print("\nSnapshot saved. You can undo this change using option [9].\n")

                oldEmail = profile["Email"]
                profile.update({"Email": email})
                saveData(all_users, msg=False)

                print("\n" + "=" * 45)
                print(f"  EMAIL UPDATED SUCCESSFULLY")
                print(f"  Old email: {oldEmail}")
                print(f"  New email: {logged_user['Profile']['Email']}")
                print("=" * 45 + "\n")

                break

        elif choice == 4:
            while True:
                new_password = input("Enter new password (or B to go back): ").strip()
                if new_password.lower() == "b":
                    print("\nReturning to settings menu...\n")
                    break
                if len(new_password) < 8:
                    print("\n[ERROR] Password must be at least 8 characters long.\n")
                    continue
                if not any(char.isalpha() for char in new_password) or not any(
                    char.isdigit() for char in new_password
                ):
                    print("\n[ERROR] Password must contain letters and numbers.\n")
                    continue
                if new_password == logged_user["Password"]:
                    print("\n[ERROR] This is already your current password.\n")
                    continue

                logged_user.update({"Password": new_password})
                saveData(all_users, msg=False)

                print("\n" + "=" * 45)
                print(f"  PASSWORD UPDATED SUCCESSFULLY")
                print("=" * 45 + "\n")

                break

        elif choice == 5:
            while True:
                contact = input("Enter emergency contact (or B to go back): ").strip()
                if contact.lower() == "b":
                    print("\nReturning to settings menu...\n")
                    break
                if not contact:
                    print("\n[ERROR] Emergency contact cannot be empty.\n")
                    continue
                if not all(
                    char.isalpha()
                    or char.isspace()
                    or char.isdigit()
                    or char in "-'.()"
                    for char in contact
                ):
                    print("\n[ERROR] Emergency contact contains invalid characters.\n")
                    continue

                logged_user["Settings"]["LastSnapshot"] = copy.deepcopy(profile)
                print("\nSnapshot saved. You can undo this change using option [9].\n")

                profile.update({"Emergency Contact": contact})
                saveData(all_users, msg=False)

                print("\n" + "=" * 45)
                print(f"  EMERGENCY CONTACT ADDED SUCCESSFULLY")
                print("=" * 45 + "\n")

                break

        elif choice == 6:
            if "Emergency Contact" not in profile:
                print("\n[ERROR] No emergency contact to remove.\n")
                continue

            logged_user["Settings"]["LastSnapshot"] = copy.deepcopy(profile)
            print("\nSnapshot saved. You can undo this change using option [9].\n")

            profile.pop("Emergency Contact", None)
            saveData(all_users, msg=False)

            print("\n" + "=" * 45)
            print(f"  EMERGENCY CONTACT REMOVED SUCCESSFULLY")
            print("=" * 45 + "\n")

        elif choice == 7:
            print("\n===== Profile =====")
            for key, value in profile.items():
                print(f"{key}: {value}")
            print("\nProfile Keys:", list(profile.keys()))
            print("Profile Values:", list(profile.values()))

        elif choice == 8:
            if logged_user["Account"]["Type"] == "Admin":
                manageAccountType(all_users)
            else:
                print("\n[ERROR] Access denied! Admins only.\n")

        elif choice == 9:
            if "LastSnapshot" not in logged_user["Settings"]:
                print("\n[ERROR] No recent changes to undo.\n")
            else:
                profile.clear()
                profile.update(logged_user["Settings"]["LastSnapshot"])
                del logged_user["Settings"]["LastSnapshot"]
                saveData(all_users, msg=False)

                print("\n" + "=" * 45)
                print(f"  LAST CHANGE HAS BEEN UNDONE")
                print("=" * 45 + "\n")


def manageAccountType(all_users):
    print("\n" + "-" * 45)
    print("           MANAGE ACCOUNT TYPE")
    print("-" * 45)

    while True:
        userIDInput = input("Enter User ID to manage (enter '-1' to cancel): ").strip()

        if userIDInput == "":
            print("\n[ERROR] Input cannot be empty.\n")
            continue

        if userIDInput == "-1":
            print("\nCancelled. Returning to settings menu...\n")
            return

        if not userIDInput.isdigit():
            print("\n[ERROR] User ID must be a number.\n")
            continue

        userID = int(userIDInput)

        foundUser = None
        for user in all_users:
            if user["ID"] == userID:
                foundUser = user
                break

        if foundUser is None:
            print("\n[ERROR] User not found.\n")
            continue

        break

    currentType = foundUser["Account"]["Type"]
    print(f"\nUser: {foundUser['Profile']['Name']} (ID: {foundUser['ID']})")
    print(f"Current account type: {currentType}")

    if currentType == "Admin":
        print("\n[ERROR] Cannot change an Admin account type.\n")
        return

    while True:
        print("\n[1] Upgrade to VIP")
        print("[2] Downgrade to Regular")
        print("[0] Cancel")

        choiceInput = input("\nEnter your choice: ").strip()

        if choiceInput == "":
            print("\n[ERROR] Choice cannot be empty.\n")
            continue

        if not choiceInput.isdigit():
            print("\n[ERROR] Invalid choice. Please enter numbers only.\n")
            continue

        choice = int(choiceInput)

        if choice == 0:
            print("\nCancelled. Returning to settings menu...\n")
            return

        if choice == 1:
            if currentType == "VIP":
                print("\n[ERROR] This user is already VIP.\n")
                return
            foundUser["Account"].update({"Type": "VIP"})
            saveData(all_users, msg=False)
            print(f"\nUser {foundUser['ID']} upgraded to VIP successfully.\n")
            return

        if choice == 2:
            if currentType == "Regular":
                print("\n[ERROR] This user is already Regular.\n")
                return
            foundUser["Account"].update({"Type": "Regular"})
            saveData(all_users, msg=False)
            print(f"\nUser {foundUser['ID']} downgraded to Regular successfully.\n")
            return

        print("\n[ERROR] Invalid choice. Please enter a value between (0-2).\n")


# this code runs only one time when the file is executed
while True:
    logged_user = homePage(USERS)

    if logged_user == "EXIT" or logged_user is None:
        break

    print("\n" + "-" * 45)
    print("              LOGGED IN AS")
    print("-" * 45)
    print(f"Name: {logged_user['Profile']['Name']}")
    print(f"ID:   {logged_user['ID']}\n")

    dashboard(logged_user, USERS)
