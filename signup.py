import tkinter as tk
from tkinter import messagebox
import os
import re
import bcrypt

# File to store user credentials
USER_FILE = "users.txt"

# Load users from the file into a dictionary
def load_users():
    users = {}
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as file:
            for line in file:
                username, email, hashed_password = line.strip().split(",")
                users[username] = {"email": email, "password": hashed_password}
    return users

# Save users from the dictionary into the file
def save_users(users):
    with open(USER_FILE, "w") as file:
        for username, data in users.items():
            file.write(f"{username},{data['email']},{data['password']}\n")

# Validate email format
def validate_email(email):
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return re.match(pattern, email) is not None

# Hash a password using bcrypt
def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

# Verify a password against its hash
def verify_password(password, hashed_password):
    return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))

# Sign up a new user
def sign_up():
    def on_sign_up():
        username = username_entry.get()
        email = email_entry.get()
        password = password_entry.get()
        confirm_password = confirm_password_entry.get()

        # Validate inputs
        if not username or not email or not password or not confirm_password:
            messagebox.showerror("Error", "All fields are required!")
            return
        
        if not validate_email(email):
            messagebox.showerror("Error", "Invalid email format!")
            return
        
        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match!")
            return
        
        users = load_users()
        if username in users:
            messagebox.showerror("Error", "Username already exists. Please choose a different one.")
            return
        
        # Hash the password
        hashed_password = hash_password(password)
        users[username] = {"email": email, "password": hashed_password}
        save_users(users)
        messagebox.showinfo("Success", "Sign up successful!")
        sign_up_window.destroy()

    # Create a new window for sign-up
    sign_up_window = tk.Toplevel(root)
    sign_up_window.title("Sign Up")
    
    tk.Label(sign_up_window, text="Username:").grid(row=0, column=0, padx=10, pady=10)
    username_entry = tk.Entry(sign_up_window)
    username_entry.grid(row=0, column=1, padx=10, pady=10)
    
    tk.Label(sign_up_window, text="Email:").grid(row=1, column=0, padx=10, pady=10)
    email_entry = tk.Entry(sign_up_window)
    email_entry.grid(row=1, column=1, padx=10, pady=10)
    
    tk.Label(sign_up_window, text="Password:").grid(row=2, column=0, padx=10, pady=10)
    password_entry = tk.Entry(sign_up_window, show="*")
    password_entry.grid(row=2, column=1, padx=10, pady=10)
    
    tk.Label(sign_up_window, text="Confirm Password:").grid(row=3, column=0, padx=10, pady=10)
    confirm_password_entry = tk.Entry(sign_up_window, show="*")
    confirm_password_entry.grid(row=3, column=1, padx=10, pady=10)
    
    tk.Button(sign_up_window, text="Sign Up", command=on_sign_up).grid(row=4, column=0, columnspan=2, pady=10)

# Login an existing user
def login():
    def on_login():
        username = username_entry.get()
        password = password_entry.get()
        
        users = load_users()
        if username in users and verify_password(password, users[username]["password"]):
            messagebox.showinfo("Success", "Login successful!")
            login_window.destroy()
            start_session(username)
        else:
            messagebox.showerror("Error", "Invalid username or password.")

    # Create a new window for login
    login_window = tk.Toplevel(root)
    login_window.title("Login")
    
    tk.Label(login_window, text="Username:").grid(row=0, column=0, padx=10, pady=10)
    username_entry = tk.Entry(login_window)
    username_entry.grid(row=0, column=1, padx=10, pady=10)
    
    tk.Label(login_window, text="Password:").grid(row=1, column=0, padx=10, pady=10)
    password_entry = tk.Entry(login_window, show="*")
    password_entry.grid(row=1, column=1, padx=10, pady=10)
    
    tk.Button(login_window, text="Login", command=on_login).grid(row=2, column=0, columnspan=2, pady=10)

# Simulate a session after login
def start_session(username):
    session_window = tk.Toplevel(root)
    session_window.title(f"Welcome, {username}!")
    
    tk.Label(session_window, text=f"Hello, {username}! You are now logged in.").pack(padx=20, pady=20)
    tk.Button(session_window, text="Logout", command=session_window.destroy).pack(pady=10)

# Main application window
root = tk.Tk()
root.title("Sign Up / Login System")

# Buttons for options
tk.Button(root, text="Sign Up", command=sign_up, width=20, height=2).pack(pady=10)
tk.Button(root, text="Login", command=login, width=20, height=2).pack(pady=10)
tk.Button(root, text="Exit", command=root.quit, width=20, height=2).pack(pady=10)

# Run the application
root.mainloop()