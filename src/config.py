"""Configuration management for Binance Futures Bot"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration class for API keys and settings"""

    # Binance API Credentials
    API_KEY = (os.getenv('BINANCE_API_KEY', '') or '').strip()
    API_SECRET = (os.getenv('BINANCE_API_SECRET', '') or '').strip()

    # API Endpoints
    BASE_URL = 'https://fapi.binance.com'
    TESTNET_URL = 'https://testnet.binancefuture.com'

    # Trading Settings
    USE_TESTNET = os.getenv('USE_TESTNET', 'True').lower() == 'true'
    DEFAULT_LEVERAGE = int(os.getenv('DEFAULT_LEVERAGE', '1'))

    # Logging
    LOG_FILE = 'bot.log'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # TWAP Settings
    TWAP_MIN_INTERVALS = 2
    TWAP_MAX_INTERVALS = 100

    # Grid Settings
    GRID_MIN_LEVELS = 2
    GRID_MAX_LEVELS = 50

    @classmethod
    def validate(cls):
        """Validate configuration"""
        if not cls.API_KEY or not cls.API_SECRET:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env file (no quotes, no spaces)")
        # Reject placeholder keys
        lower_key = cls.API_KEY.lower()
        if lower_key.startswith('your') or len(cls.API_KEY) < 24 or len(cls.API_SECRET) < 32:
            raise ValueError(
                "API keys look invalid or placeholder. Use real USDT-M Futures Testnet keys from https://testnet.binancefuture.com"
            )
        return True
