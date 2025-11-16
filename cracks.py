import itertools
import string
import time

def brute_force_crack(target, max_length=50, chars=string.ascii_lowercase + string.digits):
    """Attempt to crack a password using brute-force (very slow for long passwords)"""
    attempts = 0
    start_time = time.time()
    
    for length in range(1, max_length + 1):
        for guess in itertools.product(chars, repeat=length):
            attempts += 1
            guess = ''.join(guess)
            
            if guess == target:
                end_time = time.time()
                return True, guess, attempts, end_time - start_time
    
    end_time = time.time()
    return False, None, attempts, end_time - start_time

# Simple dictionary attack
def dictionary_attack(target, wordlist):
    """Attempt to crack using common passwords"""
    attempts = 0
    start_time = time.time()
    
    for word in wordlist:
        attempts += 1
        if word.strip() == target:
            end_time = time.time()
            return True, word, attempts, end_time - start_time
    
    end_time = time.time()
    return False, None, attempts, end_time - start_time

# Demo mode
def demo():
    print("🔓 Password Cracker Demo (Educational) 🔓")
    print("----------------------------------------")
    
    # Use a test password (in real use, this would be a hash)
    test_password = input("Enter a test password to crack (max 15 chars): ").lower()
    
    if len(test_password) > 15:
        print("Warning: For demo purposes, we'll limit to first 15 characters")
        test_password = test_password[:15]
    
    print("\n1. Brute Force Attack (a-z, 0-9)")
    success, password, attempts, time_taken = brute_force_crack(test_password)
    
    if success:
        print(f"✅ Cracked! Password: {password}")
        print(f"Attempts: {attempts:,}")
        print(f"Time: {time_taken:.2f} seconds")
    else:
        print("❌ Failed to crack (try increasing max_length)")
    
    print("\n2. Dictionary Attack (common passwords)")
    common_passwords = ["password", "123456", "qwerty", "letmein", test_password]
    success, password, attempts, time_taken = dictionary_attack(test_password, common_passwords)
    
    if success:
        print(f"✅ Cracked! Password: {password}")
        print(f"Attempts: {attempts}")
        print(f"Time: {time_taken:.4f} seconds")
    else:
        print("❌ Failed to crack (password not in dictionary)")

if __name__ == "__main__":
    demo()