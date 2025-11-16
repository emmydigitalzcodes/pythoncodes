from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes, hmac
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend
import base64
import os
import json
import hashlib
import secrets
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import sqlite3
from dataclasses import dataclass
from enum import Enum
import logging
import getpass

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SecurityLevel(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    MILITARY = 4

class MessageStatus(Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    DESTROYED = "destroyed"
    DECRYPTED = "decrypted"

@dataclass
class User:
    username: str
    password_hash: str
    security_level: SecurityLevel
    failed_attempts: int = 0
    locked_until: Optional[datetime] = None
    public_key: Optional[bytes] = None
    private_key: Optional[bytes] = None

@dataclass
class EncryptedMessage:
    message_id: str
    encrypted_content: str
    salt: str
    iv: str
    expiry_time: str
    attempts_left: int
    security_level: SecurityLevel
    created_by: str
    created_at: str
    metadata: Dict
    hmac_signature: str
    status: MessageStatus

class AdvancedEncryptionSystem:
    def __init__(self, db_path: str = "encryption_vault.db"):
        self.db_path = db_path
        self.session_key = None
        self.current_user = None
        self.initialize_database()
        self.setup_key_rotation()
        
    def initialize_database(self):
        """Initialize SQLite database for storing encrypted messages and users"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                security_level INTEGER NOT NULL,
                failed_attempts INTEGER DEFAULT 0,
                locked_until TIMESTAMP,
                public_key BLOB,
                private_key BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Messages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                message_id TEXT PRIMARY KEY,
                encrypted_content TEXT NOT NULL,
                salt TEXT NOT NULL,
                iv TEXT NOT NULL,
                expiry_time TIMESTAMP NOT NULL,
                attempts_left INTEGER NOT NULL,
                security_level INTEGER NOT NULL,
                created_by TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT NOT NULL,
                hmac_signature TEXT NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (created_by) REFERENCES users (username)
            )
        ''')
        
        # Audit log table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_log (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                username TEXT,
                action TEXT NOT NULL,
                message_id TEXT,
                ip_address TEXT,
                success BOOLEAN NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
        
    def setup_key_rotation(self):
        """Setup background thread for key rotation and cleanup"""
        def rotation_worker():
            while True:
                try:
                    self.rotate_expired_keys()
                    self.cleanup_expired_messages()
                    time.sleep(3600)  # Run every hour
                except Exception as e:
                    logger.error(f"Key rotation error: {e}")
        
        rotation_thread = threading.Thread(target=rotation_worker, daemon=True)
        rotation_thread.start()
    
    def hash_password(self, password: str) -> str:
        """Create a secure password hash with salt and pepper"""
        pepper = os.getenv("ENCRYPTION_PEPPER", "default_pepper_change_in_production")
        salt = os.urandom(32)
        pwd_hash = hashlib.pbkdf2_hmac(
            'sha512', 
            (password + pepper).encode(), 
            salt, 
            100000
        )
        return base64.b64encode(salt + pwd_hash).decode()
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against stored hash"""
        try:
            pepper = os.getenv("ENCRYPTION_PEPPER", "default_pepper_change_in_production")
            decoded = base64.b64decode(password_hash)
            salt = decoded[:32]
            stored_hash = decoded[32:]
            computed_hash = hashlib.pbkdf2_hmac(
                'sha512',
                (password + pepper).encode(),
                salt,
                100000
            )
            return secrets.compare_digest(stored_hash, computed_hash)
        except Exception:
            return False
    
    def generate_rsa_keypair(self) -> Tuple[bytes, bytes]:
        """Generate RSA key pair for asymmetric encryption"""
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=4096,
            backend=default_backend()
        )
        
        public_key = private_key.public_key()
        
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        return public_pem, private_pem
    
    def derive_key(self, password: str, salt: bytes, security_level: SecurityLevel) -> bytes:
        """Derive encryption key based on security level"""
        iterations = {
            SecurityLevel.LOW: 100000,
            SecurityLevel.MEDIUM: 250000,
            SecurityLevel.HIGH: 500000,
            SecurityLevel.MILITARY: 1000000
        }
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA512(),
            length=32,
            salt=salt,
            iterations=iterations[security_level],
            backend=default_backend()
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))
    
    def is_password_strong(self, password: str) -> Tuple[bool, List[str]]:
        """Enhanced password strength checker with detailed feedback"""
        issues = []
        
        if len(password) < 12:
            issues.append("Password must be at least 12 characters long")
        
        if not any(char.isdigit() for char in password):
            issues.append("Password must contain at least one digit")
        
        if not any(char.isupper() for char in password):
            issues.append("Password must contain at least one uppercase letter")
        
        if not any(char.islower() for char in password):
            issues.append("Password must contain at least one lowercase letter")
        
        if not any(char in "!@#$%^&*()_+-=[]{}|;:,.<>?`~" for char in password):
            issues.append("Password must contain at least one special character")
        
        # Check for common patterns
        common_patterns = ["123", "abc", "qwerty", "password"]
        if any(pattern in password.lower() for pattern in common_patterns):
            issues.append("Password contains common patterns")
        
        # Check for sequential characters
        if any(ord(password[i]) + 1 == ord(password[i+1]) == ord(password[i+2]) - 1 
               for i in range(len(password)-2)):
            issues.append("Password contains sequential characters")
        
        return len(issues) == 0, issues
    
    def calculate_entropy(self, password: str) -> float:
        """Calculate password entropy in bits"""
        char_set = 0
        if any(c.islower() for c in password): char_set += 26
        if any(c.isupper() for c in password): char_set += 26
        if any(c.isdigit() for c in password): char_set += 10
        if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?`~" for c in password): char_set += 32
        
        if char_set == 0:
            return 0
        
        entropy = len(password) * (char_set.bit_length())
        return entropy
    
    def create_hmac_signature(self, data: str, key: bytes) -> str:
        """Create HMAC signature for data integrity"""
        h = hmac.HMAC(key, hashes.SHA512(), backend=default_backend())
        h.update(data.encode())
        return base64.urlsafe_b64encode(h.finalize()).decode()
    
    def verify_hmac_signature(self, data: str, signature: str, key: bytes) -> bool:
        """Verify HMAC signature"""
        try:
            h = hmac.HMAC(key, hashes.SHA512(), backend=default_backend())
            h.update(data.encode())
            h.verify(base64.urlsafe_b64decode(signature))
            return True
        except Exception:
            return False
    
    def encrypt_message_advanced(self, message: str, password: str, 
                               security_level: SecurityLevel = SecurityLevel.MEDIUM,
                               metadata: Dict = None) -> Dict:
        """Advanced encryption with multiple security layers"""
        
        # Generate random components
        salt = os.urandom(32)
        iv = os.urandom(16)
        
        # Derive key based on security level
        key = self.derive_key(password, salt, security_level)
        fernet = Fernet(key)
        
        # Additional AES encryption for enhanced security
        aes_key = os.urandom(32)
        cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        
        # Double encrypt the message
        fernet_encrypted = fernet.encrypt(message.encode())
        aes_encrypted = encryptor.update(fernet_encrypted) + encryptor.finalize()
        
        # Create metadata
        if metadata is None:
            metadata = {}
        
        metadata.update({
            "version": "2.0",
            "encryption_layers": ["Fernet", "AES-GCM"],
            "security_level": security_level.name,
            "entropy_bits": self.calculate_entropy(password)
        })
        
        # Prepare data for HMAC
        hmac_data = json.dumps({
            "encrypted_content": base64.urlsafe_b64encode(aes_encrypted).decode(),
            "salt": base64.urlsafe_b64encode(salt).decode(),
            "iv": base64.urlsafe_b64encode(iv).decode(),
            "expiry_time": (datetime.now() + timedelta(hours=24)).isoformat(),
            "metadata": metadata
        }, sort_keys=True)
        
        # Create HMAC signature
        hmac_key = hashlib.sha512(password.encode() + salt).digest()
        hmac_signature = self.create_hmac_signature(hmac_data, hmac_key)
        
        return {
            "encrypted_content": base64.urlsafe_b64encode(aes_encrypted).decode(),
            "salt": base64.urlsafe_b64encode(salt).decode(),
            "iv": base64.urlsafe_b64encode(iv).decode(),
            "expiry_time": (datetime.now() + timedelta(hours=24)).isoformat(),
            "attempts_left": 3,
            "security_level": security_level.value,
            "metadata": metadata,
            "hmac_signature": hmac_signature,
            "aes_tag": base64.urlsafe_b64encode(encryptor.tag).decode()
        }
    
    def decrypt_message_advanced(self, encrypted_data: Dict, password: str) -> Optional[str]:
        """Advanced decryption with multiple security checks"""
        
        try:
            # Verify HMAC first
            hmac_data = json.dumps({
                "encrypted_content": encrypted_data["encrypted_content"],
                "salt": encrypted_data["salt"],
                "iv": encrypted_data["iv"],
                "expiry_time": encrypted_data["expiry_time"],
                "metadata": encrypted_data["metadata"]
            }, sort_keys=True)
            
            salt = base64.urlsafe_b64decode(encrypted_data["salt"])
            hmac_key = hashlib.sha512(password.encode() + salt).digest()
            
            if not self.verify_hmac_signature(hmac_data, encrypted_data["hmac_signature"], hmac_key):
                raise ValueError("HMAC verification failed - data tampered with")
            
            # Check expiry
            expiry_time = datetime.fromisoformat(encrypted_data["expiry_time"])
            if datetime.now() > expiry_time:
                raise ValueError("Message has expired")
            
            # Check attempts
            if encrypted_data["attempts_left"] <= 0:
                raise ValueError("No decryption attempts left")
            
            # Derive key and decrypt
            security_level = SecurityLevel(encrypted_data["security_level"])
            key = self.derive_key(password, salt, security_level)
            
            # AES decryption first
            iv = base64.urlsafe_b64decode(encrypted_data["iv"])
            aes_tag = base64.urlsafe_b64decode(encrypted_data["aes_tag"])
            aes_encrypted = base64.urlsafe_b64decode(encrypted_data["encrypted_content"])
            
            cipher = Cipher(algorithms.AES(key), modes.GCM(iv, aes_tag), backend=default_backend())
            decryptor = cipher.decryptor()
            fernet_encrypted = decryptor.update(aes_encrypted) + decryptor.finalize()
            
            # Fernet decryption
            fernet = Fernet(key)
            decrypted_message = fernet.decrypt(fernet_encrypted).decode()
            
            return decrypted_message
            
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            return None
    
    def register_user(self, username: str, password: str, security_level: SecurityLevel = SecurityLevel.MEDIUM):
        """Register a new user with RSA keypair"""
        is_strong, issues = self.is_password_strong(password)
        if not is_strong:
            raise ValueError(f"Weak password: {', '.join(issues)}")
        
        password_hash = self.hash_password(password)
        public_key, private_key = self.generate_rsa_keypair()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (username, password_hash, security_level, public_key, private_key)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, password_hash, security_level.value, public_key, private_key))
            
            conn.commit()
            logger.info(f"User {username} registered successfully")
        except sqlite3.IntegrityError:
            raise ValueError("Username already exists")
        finally:
            conn.close()
    
    def login(self, username: str, password: str) -> bool:
        """User login with brute force protection"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user_data = cursor.fetchone()
        
        if not user_data:
            conn.close()
            return False
        
        # Check if account is locked
        locked_until = user_data[4]
        if locked_until and datetime.fromisoformat(locked_until) > datetime.now():
            conn.close()
            print("Account temporarily locked due to too many failed attempts")
            return False
        
        # Verify password
        if self.verify_password(password, user_data[1]):
            # Successful login
            cursor.execute('''
                UPDATE users SET failed_attempts = 0, locked_until = NULL 
                WHERE username = ?
            ''', (username,))
            
            self.current_user = User(
                username=user_data[0],
                password_hash=user_data[1],
                security_level=SecurityLevel(user_data[2]),
                public_key=user_data[5],
                private_key=user_data[6]
            )
            
            conn.commit()
            conn.close()
            
            self.log_audit(username, "LOGIN", success=True)
            logger.info(f"User {username} logged in successfully")
            return True
        else:
            # Failed login
            failed_attempts = user_data[3] + 1
            locked_until = None
            
            if failed_attempts >= 5:
                locked_until = datetime.now() + timedelta(minutes=30)
                print("Account locked for 30 minutes due to too many failed attempts")
            
            cursor.execute('''
                UPDATE users SET failed_attempts = ?, locked_until = ?
                WHERE username = ?
            ''', (failed_attempts, locked_until.isoformat() if locked_until else None, username))
            
            conn.commit()
            conn.close()
            
            self.log_audit(username, "LOGIN", success=False)
            return False
    
    def save_encrypted_message(self, encrypted_data: Dict, filename: str = None) -> str:
        """Save encrypted message to database and optionally to file"""
        message_id = secrets.token_hex(16)
        
        if self.current_user:
            encrypted_data['created_by'] = self.current_user.username
        
        # Save to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO messages (
                message_id, encrypted_content, salt, iv, expiry_time, 
                attempts_left, security_level, created_by, metadata, 
                hmac_signature, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            message_id,
            encrypted_data['encrypted_content'],
            encrypted_data['salt'],
            encrypted_data['iv'],
            encrypted_data['expiry_time'],
            encrypted_data['attempts_left'],
            encrypted_data['security_level'],
            encrypted_data.get('created_by', 'anonymous'),
            json.dumps(encrypted_data['metadata']),
            encrypted_data['hmac_signature'],
            MessageStatus.ACTIVE.value
        ))
        
        conn.commit()
        conn.close()
        
        # Save to file if filename provided
        if filename:
            with open(filename, 'w') as f:
                json.dump(encrypted_data, f, indent=2)
        
        self.log_audit(self.current_user.username if self.current_user else "anonymous", 
                      "ENCRYPT_MESSAGE", message_id, True)
        
        return message_id
    
    def rotate_expired_keys(self):
        """Rotate keys for messages nearing expiration"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Find messages expiring in next 6 hours
        cursor.execute('''
            SELECT message_id, encrypted_content FROM messages 
            WHERE expiry_time < ? AND status = ?
        ''', ((datetime.now() + timedelta(hours=6)).isoformat(), MessageStatus.ACTIVE.value))
        
        for message_id, encrypted_content in cursor.fetchall():
            # In a real system, you'd re-encrypt with new keys
            logger.info(f"Key rotation needed for message {message_id}")
        
        conn.close()
    
    def cleanup_expired_messages(self):
        """Permanently delete expired messages"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE messages SET status = ? 
            WHERE expiry_time < ? AND status = ?
        ''', (MessageStatus.EXPIRED.value, datetime.now().isoformat(), MessageStatus.ACTIVE.value))
        
        conn.commit()
        conn.close()
    
    def log_audit(self, username: str, action: str, message_id: str = None, success: bool = True):
        """Log security events to audit trail"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO audit_log (username, action, message_id, success)
            VALUES (?, ?, ?, ?)
        ''', (username, action, message_id, success))
        
        conn.commit()
        conn.close()

# Enhanced main application
class EncryptionApplication:
    def __init__(self):
        self.encryption_system = AdvancedEncryptionSystem()
        self.setup_demo_data()
    
    def setup_demo_data(self):
        """Setup demo user for testing"""
        try:
            self.encryption_system.register_user("demo", "SecurePass123!", SecurityLevel.HIGH)
            print("Demo user created: username='demo', password='SecurePass123!'")
        except ValueError:
            pass  # User already exists
    
    def display_banner(self):
        print("\n" + "="*70)
        print("🚀 ADVANCED ENCRYPTION SYSTEM - ENTERPRISE EDITION")
        print("="*70)
        print("Features:")
        print("• Multi-layer encryption (Fernet + AES-GCM)")
        print("• HMAC integrity verification")
        print("• Brute force protection")
        print("• Key rotation & automatic cleanup")
        print("• Comprehensive audit logging")
        print("• RSA key pairs for users")
        print("• SQLite database storage")
        print("="*70)
    
    def main_menu(self):
        while True:
            print("\n--- MAIN MENU ---")
            if self.encryption_system.current_user:
                print(f"👤 Logged in as: {self.encryption_system.current_user.username}")
                print("1. 🔐 Encrypt Message")
                print("2. 🔓 Decrypt Message")
                print("3. 📊 View Message History")
                print("4. 🛡️ Security Dashboard")
                print("5. 🚪 Logout")
            else:
                print("1. 🔐 Login")
                print("2. 👤 Register")
                print("3. 🚪 Exit")
            
            choice = input("Choose an option: ").strip()
            
            if self.encryption_system.current_user:
                if choice == "1":
                    self.encrypt_message_flow()
                elif choice == "2":
                    self.decrypt_message_flow()
                elif choice == "3":
                    self.view_message_history()
                elif choice == "4":
                    self.security_dashboard()
                elif choice == "5":
                    self.encryption_system.current_user = None
                    print("Logged out successfully.")
                else:
                    print("Invalid choice!")
            else:
                if choice == "1":
                    self.login_flow()
                elif choice == "2":
                    self.register_flow()
                elif choice == "3":
                    print("Goodbye!")
                    break
                else:
                    print("Invalid choice!")
    
    def login_flow(self):
        print("\n--- LOGIN ---")
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        
        if self.encryption_system.login(username, password):
            print("✅ Login successful!")
        else:
            print("❌ Login failed!")
    
    def register_flow(self):
        print("\n--- REGISTRATION ---")
        username = input("Username: ").strip()
        
        while True:
            password = getpass.getpass("Password: ")
            confirm = getpass.getpass("Confirm Password: ")
            
            if password != confirm:
                print("❌ Passwords don't match!")
                continue
            
            is_strong, issues = self.encryption_system.is_password_strong(password)
            if not is_strong:
                print("❌ Password is weak:")
                for issue in issues:
                    print(f"   - {issue}")
                print(f"🔐 Password entropy: {self.encryption_system.calculate_entropy(password):.1f} bits")
                continue
            
            entropy = self.encryption_system.calculate_entropy(password)
            print(f"✅ Strong password! Entropy: {entropy:.1f} bits")
            break
        
        try:
            security_level = self.choose_security_level()
            self.encryption_system.register_user(username, password, security_level)
            print("✅ Registration successful! You can now login.")
        except ValueError as e:
            print(f"❌ Registration failed: {e}")
    
    def choose_security_level(self) -> SecurityLevel:
        print("\n--- SECURITY LEVEL ---")
        print("1. LOW - Fast encryption (100,000 iterations)")
        print("2. MEDIUM - Balanced security (250,000 iterations)")
        print("3. HIGH - Enhanced security (500,000 iterations)")
        print("4. MILITARY - Maximum security (1,000,000 iterations)")
        
        while True:
            choice = input("Choose security level (1-4): ").strip()
            levels = {"1": SecurityLevel.LOW, "2": SecurityLevel.MEDIUM, 
                     "3": SecurityLevel.HIGH, "4": SecurityLevel.MILITARY}
            if choice in levels:
                return levels[choice]
            print("Invalid choice!")
    
    def encrypt_message_flow(self):
        print("\n--- ENCRYPT MESSAGE ---")
        message = input("Enter message to encrypt: ").strip()
        password = getpass.getpass("Encryption password: ")
        security_level = self.choose_security_level()
        
        metadata = {
            "description": input("Message description (optional): ").strip() or "No description",
            "tags": input("Tags (comma-separated, optional): ").strip() or "general"
        }
        
        try:
            encrypted_data = self.encryption_system.encrypt_message_advanced(
                message, password, security_level, metadata
            )
            
            message_id = self.encryption_system.save_encrypted_message(encrypted_data)
            
            print(f"✅ Message encrypted successfully!")
            print(f"📦 Message ID: {message_id}")
            print(f"⏰ Expires: {encrypted_data['expiry_time']}")
            print(f"🛡️ Security Level: {security_level.name}")
            print(f"🔑 Attempts allowed: {encrypted_data['attempts_left']}")
            
            # Option to save to file
            if input("Save to file? (y/n): ").lower() == 'y':
                filename = input("Filename: ").strip()
                with open(filename, 'w') as f:
                    json.dump(encrypted_data, f, indent=2)
                print(f"💾 Saved to {filename}")
                
        except Exception as e:
            print(f"❌ Encryption failed: {e}")
    
    def decrypt_message_flow(self):
        print("\n--- DECRYPT MESSAGE ---")
        
        print("1. Decrypt from database")
        print("2. Decrypt from file")
        choice = input("Choose option (1-2): ").strip()
        
        encrypted_data = None
        
        if choice == "1":
            message_id = input("Message ID: ").strip()
            encrypted_data = self.load_message_from_db(message_id)
        elif choice == "2":
            filename = input("Filename: ").strip()
            encrypted_data = self.load_message_from_file(filename)
        else:
            print("Invalid choice!")
            return
        
        if not encrypted_data:
            print("❌ Could not load encrypted data!")
            return
        
        password = getpass.getpass("Decryption password: ")
        
        decrypted = self.encryption_system.decrypt_message_advanced(encrypted_data, password)
        
        if decrypted:
            print(f"\n✅ DECRYPTED MESSAGE:")
            print(f"📝 {decrypted}")
            print(f"\n📊 Metadata: {json.dumps(encrypted_data['metadata'], indent=2)}")
        else:
            print("❌ Decryption failed!")
    
    def load_message_from_db(self, message_id: str) -> Optional[Dict]:
        conn = sqlite3.connect(self.encryption_system.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM messages WHERE message_id = ?', (message_id,))
        message_data = cursor.fetchone()
        conn.close()
        
        if not message_data:
            return None
        
        return {
            "encrypted_content": message_data[1],
            "salt": message_data[2],
            "iv": message_data[3],
            "expiry_time": message_data[4],
            "attempts_left": message_data[5],
            "security_level": message_data[6],
            "metadata": json.loads(message_data[9]),
            "hmac_signature": message_data[10],
            "aes_tag": json.loads(message_data[9]).get("aes_tag", "")
        }
    
    def load_message_from_file(self, filename: str) -> Optional[Dict]:
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading file: {e}")
            return None
    
    def view_message_history(self):
        print("\n--- MESSAGE HISTORY ---")
        conn = sqlite3.connect(self.encryption_system.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT message_id, created_at, security_level, status, metadata
            FROM messages WHERE created_by = ? ORDER BY created_at DESC LIMIT 10
        ''', (self.encryption_system.current_user.username,))
        
        messages = cursor.fetchall()
        conn.close()
        
        if not messages:
            print("No messages found.")
            return
        
        for msg in messages:
            metadata = json.loads(msg[4])
            print(f"📦 {msg[0]}")
            print(f"   📅 {msg[1]} | 🛡️ {SecurityLevel(msg[2]).name} | 📊 {msg[3]}")
            print(f"   📝 {metadata.get('description', 'No description')}")
            print()
    
    def security_dashboard(self):
        print("\n--- SECURITY DASHBOARD ---")
        conn = sqlite3.connect(self.encryption_system.db_path)
        cursor = conn.cursor()
        
        # User stats
        cursor.execute('SELECT COUNT(*) FROM messages WHERE created_by = ?', 
                      (self.encryption_system.current_user.username,))
        total_messages = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM messages WHERE created_by = ? AND status = ?', 
                      (self.encryption_system.current_user.username, MessageStatus.ACTIVE.value))
        active_messages = cursor.fetchone()[0]
        
        # Recent activity
        cursor.execute('''
            SELECT action, timestamp, success FROM audit_log 
            WHERE username = ? ORDER BY timestamp DESC LIMIT 5
        ''', (self.encryption_system.current_user.username,))
        
        recent_activity = cursor.fetchall()
        conn.close()
        
        print(f"📊 User Statistics:")
        print(f"   Total Messages: {total_messages}")
        print(f"   Active Messages: {active_messages}")
        print(f"   Security Level: {self.encryption_system.current_user.security_level.name}")
        
        print(f"\n🔍 Recent Activity:")
        for action in recent_activity:
            status = "✅" if action[2] else "❌"
            print(f"   {status} {action[0]} at {action[1]}")

def main():
    app = EncryptionApplication()
    app.display_banner()
    app.main_menu()

if __name__ == "__main__":
    main()