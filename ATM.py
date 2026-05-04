import json
import os
import random
from datetime import datetime

DATA_FILE = "bank_accounts.json"

# ── Load / Save ───────────────────────────────────────────────────────────────

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ── Helpers ───────────────────────────────────────────────────────────────────

def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def generate_account_number():
    return str(random.randint(1000000000, 9999999999))

def mask_pin(pin):
    return "*" * len(str(pin))

def get_amount(prompt):
    while True:
        try:
            amount = float(input(prompt))
            if amount <= 0:
                print("  Amount must be greater than zero.")
            else:
                return round(amount, 2)
        except ValueError:
            print("  Invalid input. Enter a numeric amount.")

# ── Account Management ────────────────────────────────────────────────────────

def create_account(data):
    print("\n--- Create New Account ---")
    name = input("Full Name       : ").strip().title()
    while True:
        pin = input("Set 4-digit PIN  : ").strip()
        if pin.isdigit() and len(pin) == 4:
            confirm = input("Confirm PIN      : ").strip()
            if pin == confirm:
                break
            print("  PINs do not match. Try again.")
        else:
            print("  PIN must be exactly 4 digits.")

    opening = get_amount("Opening Deposit (min ₹500): ")
    if opening < 500:
        print("  Minimum opening deposit is ₹500. Account not created.")
        return

    acc_no = generate_account_number()
    while acc_no in data:
        acc_no = generate_account_number()

    data[acc_no] = {
        "name":        name,
        "pin":         pin,
        "balance":     opening,
        "transactions": [
            {"type": "Account Opened", "amount": opening, "time": timestamp()}
        ]
    }
    save_data(data)
    print(f"\n✔ Account created successfully!")
    print(f"  Account Holder : {name}")
    print(f"  Account Number : {acc_no}")
    print(f"  Opening Balance: ₹{opening:.2f}")
    print("  Please note your account number for login.")

def authenticate(data):
    print("\n--- ATM Login ---")
    acc_no = input("Account Number: ").strip()
    if acc_no not in data:
        print("  Account not found.")
        return None, None
    pin = input("Enter PIN     : ").strip()
    if data[acc_no]["pin"] != pin:
        print("  Incorrect PIN.")
        return None, None
    print(f"\n  Welcome, {data[acc_no]['name']}!")
    return acc_no, data[acc_no]

# ── Transactions ──────────────────────────────────────────────────────────────

def check_balance(account):
    print(f"\n  Account Holder : {account['name']}")
    print(f"  Available Balance: ₹{account['balance']:.2f}")

def deposit(data, acc_no, account):
    print("\n--- Deposit ---")
    amount = get_amount("Enter deposit amount: ₹")
    account["balance"] = round(account["balance"] + amount, 2)
    account["transactions"].append({
        "type": "Deposit", "amount": amount, "time": timestamp()
    })
    save_data(data)
    print(f"  ✔ ₹{amount:.2f} deposited successfully.")
    print(f"  Updated Balance: ₹{account['balance']:.2f}")

def withdraw(data, acc_no, account):
    print("\n--- Withdrawal ---")
    amount = get_amount("Enter withdrawal amount: ₹")
    if amount > account["balance"]:
        print(f"  Insufficient balance. Available: ₹{account['balance']:.2f}")
        return
    account["balance"] = round(account["balance"] - amount, 2)
    account["transactions"].append({
        "type": "Withdrawal", "amount": amount, "time": timestamp()
    })
    save_data(data)
    print(f"  ✔ ₹{amount:.2f} withdrawn successfully.")
    print(f"  Remaining Balance: ₹{account['balance']:.2f}")

def transfer(data, acc_no, account):
    print("\n--- Fund Transfer ---")
    target = input("Enter recipient account number: ").strip()
    if target == acc_no:
        print("  Cannot transfer to your own account.")
        return
    if target not in data:
        print("  Recipient account not found.")
        return
    amount = get_amount("Enter transfer amount: ₹")
    if amount > account["balance"]:
        print(f"  Insufficient balance. Available: ₹{account['balance']:.2f}")
        return
    account["balance"] = round(account["balance"] - amount, 2)
    data[target]["balance"] = round(data[target]["balance"] + amount, 2)
    note = f"Transfer to {target}"
    account["transactions"].append({"type": note, "amount": amount, "time": timestamp()})
    data[target]["transactions"].append({
        "type": f"Transfer from {acc_no}", "amount": amount, "time": timestamp()
    })
    save_data(data)
    print(f"  ✔ ₹{amount:.2f} transferred to {data[target]['name']} ({target}).")
    print(f"  Remaining Balance: ₹{account['balance']:.2f}")

def mini_statement(account):
    print("\n--- Mini Statement (Last 5 Transactions) ---")
    txns = account["transactions"][-5:]
    if not txns:
        print("  No transactions found.")
        return
    print(f"\n  {'Type':<30} {'Amount (₹)':<14} {'Date & Time'}")
    print("  " + "-" * 65)
    for t in reversed(txns):
        print(f"  {t['type']:<30} {t['amount']:<14.2f} {t['time']}")
    print(f"\n  Current Balance: ₹{account['balance']:.2f}")

def change_pin(data, acc_no, account):
    print("\n--- Change PIN ---")
    old = input("Enter current PIN : ").strip()
    if old != account["pin"]:
        print("  Incorrect current PIN.")
        return
    while True:
        new = input("Enter new PIN      : ").strip()
        if new.isdigit() and len(new) == 4:
            confirm = input("Confirm new PIN    : ").strip()
            if new == confirm:
                break
            print("  PINs do not match.")
        else:
            print("  PIN must be exactly 4 digits.")
    account["pin"] = new
    account["transactions"].append({"type": "PIN Changed", "amount": 0, "time": timestamp()})
    save_data(data)
    print("  ✔ PIN changed successfully.")

# ── Session Menu ──────────────────────────────────────────────────────────────

def session_menu(data, acc_no):
    account = data[acc_no]
    options = {
        "1": ("Check Balance",      lambda: check_balance(account)),
        "2": ("Deposit",            lambda: deposit(data, acc_no, account)),
        "3": ("Withdraw",           lambda: withdraw(data, acc_no, account)),
        "4": ("Fund Transfer",      lambda: transfer(data, acc_no, account)),
        "5": ("Mini Statement",     lambda: mini_statement(account)),
        "6": ("Change PIN",         lambda: change_pin(data, acc_no, account)),
        "7": ("Logout",             None),
    }
    while True:
        print("\n--- Account Menu ---")
        for key, (label, _) in options.items():
            print(f"  {key}. {label}")
        choice = input("\nEnter choice: ").strip()
        if choice == "7":
            print(f"\n  Thank you for banking with us, {account['name']}. Goodbye!")
            break
        elif choice in options:
            options[choice][1]()
        else:
            print("  Invalid choice. Try again.")

# ── Main Menu ─────────────────────────────────────────────────────────────────

def main():
    data = load_data()
    print("=" * 45)
    print("       Welcome to Python ATM System")
    print("=" * 45)

    while True:
        print("\n--- Main Menu ---")
        print("  1. Create New Account")
        print("  2. Login")
        print("  3. Exit")
        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            create_account(data)
        elif choice == "2":
            acc_no, account = authenticate(data)
            if acc_no:
                session_menu(data, acc_no)
        elif choice == "3":
            print("\n  Thank you for using Python ATM. Goodbye!")
            break
        else:
            print("  Invalid choice. Try again.")

if __name__ == "__main__":
    main()
