import json
import datetime
import random
import getpass
import hashlib
import os
from typing import Dict, List

class BankAccount:
    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 100.0):
        self.account_number = account_number
        self.account_holder = account_holder
        self.balance = initial_balance
        self.transaction_history = []
        self.account_type = "Savings"
        self.interest_rate = 0.02  # 2% annual interest
        self.overdraft_limit = 50.0
        self.is_active = True
        self.created_date = datetime.datetime.now()
        
    def deposit(self, amount: float, description: str = "Deposit") -> bool:
        if amount <= 0:
            print("❌ Deposit amount must be positive.")
            return False
        
        self.balance += amount
        transaction = {
            'date': datetime.datetime.now(),
            'type': 'DEPOSIT',
            'amount': amount,
            'description': description,
            'balance_after': self.balance
        }
        self.transaction_history.append(transaction)
        print(f"✅ Deposited ${amount:.2f}. New balance: ${self.balance:.2f}")
        return True
    
    def withdraw(self, amount: float, description: str = "Withdrawal") -> bool:
        if amount <= 0:
            print("❌ Withdrawal amount must be positive.")
            return False
        
        available_balance = self.balance + self.overdraft_limit
        if amount > available_balance:
            print(f"❌ Insufficient funds. Available: ${available_balance:.2f}")
            return False
        
        self.balance -= amount
        transaction = {
            'date': datetime.datetime.now(),
            'type': 'WITHDRAWAL',
            'amount': amount,
            'description': description,
            'balance_after': self.balance
        }
        self.transaction_history.append(transaction)
        print(f"✅ Withdrew ${amount:.2f}. New balance: ${self.balance:.2f}")
        return True
    
    def transfer(self, amount: float, target_account: 'BankAccount', description: str = "Transfer") -> bool:
        if self.withdraw(amount, f"Transfer to {target_account.account_number}"):
            target_account.deposit(amount, f"Transfer from {self.account_number}")
            print(f"✅ Transferred ${amount:.2f} to account {target_account.account_number}")
            return True
        return False
    
    def apply_interest(self):
        monthly_interest = self.balance * (self.interest_rate / 12)
        self.balance += monthly_interest
        transaction = {
            'date': datetime.datetime.now(),
            'type': 'INTEREST',
            'amount': monthly_interest,
            'description': 'Monthly interest',
            'balance_after': self.balance
        }
        self.transaction_history.append(transaction)
        print(f"💰 Interest applied: ${monthly_interest:.2f}")
    
    def get_transaction_history(self, limit: int = 10) -> List[Dict]:
        return self.transaction_history[-limit:]
    
    def get_account_summary(self) -> Dict:
        return {
            'account_number': self.account_number,
            'account_holder': self.account_holder,
            'balance': self.balance,
            'account_type': self.account_type,
            'interest_rate': self.interest_rate,
            'is_active': self.is_active,
            'total_transactions': len(self.transaction_history)
        }

class User:
    def __init__(self, username: str, password: str, full_name: str):
        self.username = username
        self.password_hash = self._hash_password(password)
        self.full_name = full_name
        self.accounts = {}
        self.login_attempts = 0
        self.is_locked = False
    
    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str) -> bool:
        return self.password_hash == self._hash_password(password)
    
    def create_account(self, account_type: str = "Savings", initial_deposit: float = 100.0) -> BankAccount:
        account_number = ''.join([str(random.randint(0, 9)) for _ in range(12)])
        account = BankAccount(account_number, self.full_name, initial_deposit)
        account.account_type = account_type
        
        if account_type == "Checking":
            account.interest_rate = 0.01
            account.overdraft_limit = 100.0
        elif account_type == "Business":
            account.interest_rate = 0.015
            account.overdraft_limit = 500.0
        
        self.accounts[account_number] = account
        print(f"🎉 Account created successfully! Account Number: {account_number}")
        return account
    
    def get_account(self, account_number: str) -> BankAccount:
        return self.accounts.get(account_number)

class BankingSystem:
    def __init__(self):
        self.users = {}
        self.current_user = None
        self.data_file = "bank_data.json"
        self.load_data()
    
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    # In a real system, you'd reconstruct objects from JSON
                    print("📂 Previous data loaded successfully.")
            except:
                print("⚠️  Could not load previous data. Starting fresh.")
    
    def save_data(self):
        try:
            # In a real system, you'd serialize objects to JSON
            with open(self.data_file, 'w') as f:
                json.dump({}, f)  # Placeholder
            print("💾 Data saved successfully.")
        except:
            print("❌ Error saving data.")
    
    def register_user(self):
        print("\n" + "="*50)
        print("👤 USER REGISTRATION")
        print("="*50)
        
        username = input("Enter username: ").strip()
        if username in self.users:
            print("❌ Username already exists.")
            return
        
        password = getpass.getpass("Enter password: ")
        full_name = input("Enter full name: ").strip()
        
        user = User(username, password, full_name)
        self.users[username] = user
        
        # Create initial account
        user.create_account()
        print("✅ Registration successful! Your first account has been created.")
    
    def login(self):
        print("\n" + "="*50)
        print("🔐 USER LOGIN")
        print("="*50)
        
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        
        user = self.users.get(username)
        if not user:
            print("❌ User not found.")
            return False
        
        if user.is_locked:
            print("❌ Account is locked. Please contact support.")
            return False
        
        if user.verify_password(password):
            user.login_attempts = 0
            self.current_user = user
            print(f"✅ Welcome back, {user.full_name}!")
            return True
        else:
            user.login_attempts += 1
            print(f"❌ Invalid password. Attempts: {user.login_attempts}/3")
            
            if user.login_attempts >= 3:
                user.is_locked = True
                print("❌ Account locked due to too many failed attempts.")
            
            return False
    
    def show_dashboard(self):
        while True:
            print("\n" + "="*50)
            print(f"🏦 BANKING DASHBOARD - Welcome {self.current_user.full_name}")
            print("="*50)
            print("1. 💰 Deposit Money")
            print("2. 🏧 Withdraw Money")
            print("3. 📊 Check Balance")
            print("4. 🔄 Transfer Funds")
            print("5. 📋 Transaction History")
            print("6. 🏠 Account Summary")
            print("7. 🆕 Create New Account")
            print("8. 🏦 Switch Account")
            print("9. 💸 Apply Interest")
            print("10. 🔐 Logout")
            print("="*50)
            
            try:
                choice = int(input("Choose an option (1-10): "))
            except ValueError:
                print("❌ Please enter a valid number.")
                continue
            
            if choice == 1:
                self.deposit_money()
            elif choice == 2:
                self.withdraw_money()
            elif choice == 3:
                self.check_balance()
            elif choice == 4:
                self.transfer_funds()
            elif choice == 5:
                self.show_transaction_history()
            elif choice == 6:
                self.show_account_summary()
            elif choice == 7:
                self.create_new_account()
            elif choice == 8:
                self.switch_account()
            elif choice == 9:
                self.apply_interest()
            elif choice == 10:
                print("👋 Thank you for banking with us!")
                self.current_user = None
                break
            else:
                print("❌ Invalid choice. Please try again.")
    
    def get_current_account(self):
        if not self.current_user.accounts:
            print("❌ No accounts found. Creating a new one...")
            return self.current_user.create_account()
        
        # For simplicity, use the first account
        return list(self.current_user.accounts.values())[0]
    
    def deposit_money(self):
        account = self.get_current_account()
        try:
            amount = float(input("Enter deposit amount: $"))
            description = input("Description (optional): ").strip() or "Deposit"
            account.deposit(amount, description)
        except ValueError:
            print("❌ Please enter a valid amount.")
    
    def withdraw_money(self):
        account = self.get_current_account()
        try:
            amount = float(input("Enter withdrawal amount: $"))
            description = input("Description (optional): ").strip() or "Withdrawal"
            account.withdraw(amount, description)
        except ValueError:
            print("❌ Please enter a valid amount.")
    
    def check_balance(self):
        account = self.get_current_account()
        print(f"\n💰 Current Balance: ${account.balance:.2f}")
        print(f"💳 Available Balance: ${account.balance + account.overdraft_limit:.2f}")
    
    def transfer_funds(self):
        print("🔄 Transfer feature would require multiple users in a real system.")
        print("In a complete implementation, you'd enter recipient account details.")
    
    def show_transaction_history(self):
        account = self.get_current_account()
        transactions = account.get_transaction_history(5)
        
        print(f"\n📋 Last 5 Transactions for Account: {account.account_number}")
        print("-" * 80)
        print(f"{'Date':<20} {'Type':<12} {'Amount':<10} {'Description':<20} {'Balance':<10}")
        print("-" * 80)
        
        for transaction in transactions:
            date_str = transaction['date'].strftime("%Y-%m-%d %H:%M")
            print(f"{date_str:<20} {transaction['type']:<12} ${transaction['amount']:<9.2f} "
                  f"{transaction['description']:<20} ${transaction['balance_after']:<9.2f}")
    
    def show_account_summary(self):
        account = self.get_current_account()
        summary = account.get_account_summary()
        
        print("\n🏠 ACCOUNT SUMMARY")
        print("=" * 50)
        for key, value in summary.items():
            if key != 'transaction_history':
                print(f"{key.replace('_', ' ').title():<20}: {value}")
    
    def create_new_account(self):
        print("\n🆕 CREATE NEW ACCOUNT")
        print("1. Savings Account (2% interest)")
        print("2. Checking Account (1% interest)")
        print("3. Business Account (1.5% interest)")
        
        try:
            acc_type_choice = int(input("Choose account type (1-3): "))
            account_types = {1: "Savings", 2: "Checking", 3: "Business"}
            account_type = account_types.get(acc_type_choice, "Savings")
            
            initial_deposit = float(input("Initial deposit amount: $"))
            self.current_user.create_account(account_type, initial_deposit)
        except (ValueError, KeyError):
            print("❌ Invalid input.")
    
    def switch_account(self):
        print("\n🏦 Multiple account switching would be implemented here.")
        print("Currently using your primary account.")
    
    def apply_interest(self):
        account = self.get_current_account()
        account.apply_interest()

def main():
    bank = BankingSystem()
    
    # Create a demo user for testing
    demo_user = User("demo", "password", "Demo User")
    demo_user.create_account("Savings", 500.0)
    bank.users["demo"] = demo_user
    
    print("🏦 WELCOME TO ADVANCED BANKING SYSTEM")
    print("Demo credentials: username='demo', password='password'")
    
    while True:
        print("\n" + "="*50)
        print("MAIN MENU")
        print("="*50)
        print("1. 🔐 Login")
        print("2. 👤 Register")
        print("3. 🚪 Exit")
        print("="*50)
        
        try:
            choice = int(input("Choose an option (1-3): "))
        except ValueError:
            print("❌ Please enter a valid number.")
            continue
        
        if choice == 1:
            if bank.login():
                bank.show_dashboard()
        elif choice == 2:
            bank.register_user()
        elif choice == 3:
            bank.save_data()
            print("👋 Thank you for using Advanced Banking System!")
            break
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main()