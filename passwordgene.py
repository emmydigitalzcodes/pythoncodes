import random
import string

def generate_password(length=12, use_uppercase=True, use_digits=True, use_special=True):
    """Generate a random password with customizable complexity"""
    
    # Define character sets
    lowercase = string.ascii_lowercase
    uppercase = string.ascii_uppercase if use_uppercase else ''
    digits = string.digits if use_digits else ''
    special = '!@#$%^&*()' if use_special else ''
    
    # Combine all allowed characters
    all_chars = lowercase + uppercase + digits + special
    
    # Ensure password contains at least one character from each selected set
    password = []
    if use_uppercase:
        password.append(random.choice(uppercase))
    if use_digits:
        password.append(random.choice(digits))
    if use_special:
        password.append(random.choice(special))
    
    # Fill the rest with random characters
    remaining_length = length - len(password)
    password.extend(random.choice(all_chars) for _ in range(remaining_length))
    
    # Shuffle to avoid predictable patterns
    random.shuffle(password)
    
    return ''.join(password)

# User interface
print("🔐 Password Generator 🔐")
print("-----------------------")

length = int(input("Password length (8-32): "))
if length < 8 or length > 32:
    length = 12
    print("Using default length of 12")

uppercase = input("Include uppercase letters? (y/n): ").lower() == 'y'
digits = input("Include digits? (y/n): ").lower() == 'y'
special = input("Include special characters? (y/n): ").lower() == 'y'

# Generate and display password
password = generate_password(length, uppercase, digits, special)
print("\nYour new password is:")
print("-----------------------")
print(password)
print("-----------------------")
print("(Don't forget to store it securely!)")