import os, base64
from Crypto.Random import get_random_bytes

def get_aes_key() -> bytes:
    """Load AES key from env var or generate and print one"""
    key_b64 = os.environ.get("C2_AES_KEY")
    if not key_b64:
        # Generate a new key and tell operator to set it
        new_key = get_random_bytes(32)
        print("[!] C2_AES_KEY not set. Run this once and export it:")
        print(f'    export C2_AES_KEY="{base64.b64encode(new_key).decode()}"')
        return new_key
    return base64.b64decode(key_b64)

def get_secret_key() -> str:
    return os.environ.get("C2_SECRET_KEY", "fallback_dev_key_change_me")
