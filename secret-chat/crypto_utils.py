import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def derive_key(password: str, salt: bytes) -> bytes:
    """
    Derive a 32-byte key from password using PBKDF2-HMAC-SHA256.
    
    Args:
        password: The password string
        salt: 16-byte salt for key derivation
        
    Returns:
        32-byte key suitable for Fernet encryption
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=390000,
    )
    key = kdf.derive(password.encode('utf-8'))
    return base64.urlsafe_b64encode(key)


def generate_salt() -> bytes:
    """
    Generate a random 16-byte salt.
    
    Returns:
        16-byte random salt
    """
    return os.urandom(16)


def create_fernet(password: str, salt: bytes) -> Fernet:
    """
    Create a Fernet instance from password and salt.
    
    Args:
        password: The password string
        salt: 16-byte salt for key derivation
        
    Returns:
        Fernet instance for encryption/decryption
    """
    key = derive_key(password, salt)
    return Fernet(key)
