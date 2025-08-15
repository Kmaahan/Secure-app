#!/usr/bin/env python3
"""
Test script to verify crypto functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from crypto_utils import generate_salt, create_fernet, derive_key
from cryptography.fernet import InvalidToken


def test_crypto():
    """Test the crypto functionality."""
    print("Testing crypto functionality...")
    
    # Test salt generation
    salt1 = generate_salt()
    salt2 = generate_salt()
    assert len(salt1) == 16, f"Salt length should be 16, got {len(salt1)}"
    assert len(salt2) == 16, f"Salt length should be 16, got {len(salt2)}"
    assert salt1 != salt2, "Salts should be different"
    print("✓ Salt generation works correctly")
    
    # Test key derivation
    password = "test_password_123"
    key1 = derive_key(password, salt1)
    key2 = derive_key(password, salt1)
    assert key1 == key2, "Same password and salt should produce same key"
    print("✓ Key derivation is deterministic")
    
    # Test Fernet creation and encryption/decryption
    fernet = create_fernet(password, salt1)
    test_message = "Hello, this is a test message!"
    encrypted = fernet.encrypt(test_message.encode('utf-8'))
    decrypted = fernet.decrypt(encrypted)
    assert decrypted.decode('utf-8') == test_message, "Decryption should match original"
    print("✓ Encryption/decryption works correctly")
    
    # Test wrong password fails
    wrong_fernet = create_fernet("wrong_password", salt1)
    try:
        wrong_fernet.decrypt(encrypted)
        assert False, "Decryption with wrong password should fail"
    except InvalidToken:
        print("✓ Wrong password correctly fails decryption")
    
    # Test wrong salt fails
    wrong_salt_fernet = create_fernet(password, salt2)
    try:
        wrong_salt_fernet.decrypt(encrypted)
        assert False, "Decryption with wrong salt should fail"
    except InvalidToken:
        print("✓ Wrong salt correctly fails decryption")
    
    print("\nAll crypto tests passed! ✓")


if __name__ == "__main__":
    test_crypto()
