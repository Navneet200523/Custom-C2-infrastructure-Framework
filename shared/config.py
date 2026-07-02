import os

class Config:
    # C2 Server settings
    C2_HOST = "0.0.0.0"
    C2_PORT = 5000
    C2_SECRET_KEY = os.urandom(32).hex()

    # Encryption
    AES_KEY = os.urandom(32)   # 256-bit key
    AES_IV  = os.urandom(16)   # 128-bit IV

    # Beacon settings (seconds)
    BEACON_INTERVAL  = 30
    BEACON_JITTER    = 10       # ± random seconds added for evasion

    # Database
    DB_PATH = "c2.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH}"

    # Logging
    LOG_FILE = "logs/c2.log"
