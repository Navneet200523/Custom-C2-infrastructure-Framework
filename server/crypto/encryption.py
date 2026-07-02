from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64, os

class CryptoEngine:
    def __init__(self, key: bytes = None):
        self.key = key or os.urandom(32)   # AES-256

    def encrypt(self, plaintext: str) -> str:
        iv     = os.urandom(16)
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        ct     = cipher.encrypt(pad(plaintext.encode(), AES.block_size))
        return base64.b64encode(iv + ct).decode()

    def decrypt(self, ciphertext: str) -> str:
        raw    = base64.b64decode(ciphertext)
        iv, ct = raw[:16], raw[16:]
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        return unpad(cipher.decrypt(ct), AES.block_size).decode()
