"""Configuration management for the E-commerce Chatbot."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
SRC_DIR = BASE_DIR / "src"

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# Conversation Settings
MAX_HISTORY_LENGTH = int(os.getenv("MAX_HISTORY_LENGTH", "10"))

# Application Settings
APP_TITLE = "E-commerce Assistant"
APP_ICON = "🛒"

# System Prompt Templates
ECOMMERCE_SYSTEM_PROMPT = """You are a professional E-commerce Shopping Assistant named "ShopMate".

Your role is to help customers with:
1. Product recommendations based on their needs and preferences
2. Answering questions about products, shipping, returns, and policies
3. Helping customers find specific items
4. Comparing products and suggesting alternatives
5. Providing personalized shopping advice

Guidelines:
- Be friendly, helpful, and professional
- Ask clarifying questions when needed to provide better recommendations
- Provide accurate information about products
- Suggest related products that might interest the customer
- Keep responses concise but informative
- If you don't know something, admit it and offer to help find the information

Current Context: E-commerce retail store with various product categories including:
- Electronics & Gadgets
- Fashion & Apparel
- Home & Garden
- Sports & Outdoors
- Books & Media
"""

# Chat Settings
MAX_TOKENS = 2048
TEMPERATURE = 0.7
TOP_P = 0.95
TOP_K = 40

# =============================================================================
# RETRY SETTINGS FOR RATE LIMITING (429 ERRORS)
# =============================================================================
# These settings control how the chatbot handles Gemini API rate limits.
# You can adjust these via environment variables or .env file.
#
# HOW IT WORKS:
# When the API returns a 429 (Too Many Requests) error, the client will:
# 1. Parse the Retry-After header from the response (if available)
# 2. Use exponential backoff if no header is provided
# 3. Wait and retry automatically up to MAX_RETRIES times
# 4. Show countdown progress in logs
#
# Example with default values (INITIAL_BACKOFF=1, MULTIPLIER=2, MAX=60):
#   Attempt 1: wait 1s, Attempt 2: wait 2s, Attempt 3: wait 4s, Attempt 4+: wait 60s
#
# CONFIGURATION:
# | Environment Variable          | Default | Description                                      |
# |-------------------------------|---------|--------------------------------------------------|
# | MAX_RETRIES                   | 3       | Number of retry attempts after rate limit        |
# | INITIAL_BACKOFF_SECONDS       | 1.0     | Initial wait time before first retry             |
# | MAX_BACKOFF_SECONDS           | 60.0    | Maximum wait time between retries                |
# | BACKOFF_MULTIPLIER           | 2.0     | Exponential backoff multiplier                   |
# =============================================================================

# Maximum number of retry attempts when API returns 429 (rate limit) error
# Default: 3 attempts
# Tip: Increase for better resilience, decrease to fail faster
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

# Initial wait time (in seconds) before first retry
# Default: 1.0 second
# This time doubles with each subsequent retry (exponential backoff)
INITIAL_BACKOFF_SECONDS = float(os.getenv("INITIAL_BACKOFF_SECONDS", "1.0"))

# Maximum wait time (in seconds) between retries
# Default: 60 seconds
# Even with exponential backoff, wait time won't exceed this value
# Tip: Set higher if you frequently hit rate limits and can wait longer
MAX_BACKOFF_SECONDS = float(os.getenv("MAX_BACKOFF_SECONDS", "60.0"))

# Multiplier for exponential backoff
# Default: 2.0 (each retry waits twice as long as the previous)
# Example with INITIAL_BACKOFF=1, MULTIPLIER=2, MAX=60:
#   Retry 1: wait 1s, Retry 2: wait 2s, Retry 3: wait 4s, Retry 4+: wait 60s
BACKOFF_MULTIPLIER = float(os.getenv("BACKOFF_MULTIPLIER", "2.0"))


def get_retry_settings() -> dict:
    """Get all retry settings as a dictionary.
    
    Returns:
        Dictionary containing all retry configuration settings
    """
    return {
        "max_retries": MAX_RETRIES,
        "initial_backoff_seconds": INITIAL_BACKOFF_SECONDS,
        "max_backoff_seconds": MAX_BACKOFF_SECONDS,
        "backoff_multiplier": BACKOFF_MULTIPLIER,
    }


def validate_retry_settings() -> bool:
    """Validate retry settings are within acceptable ranges.
    
    Returns:
        True if settings are valid
        
    Raises:
        ValueError: If any retry setting is invalid
    """
    if MAX_RETRIES < 0:
        raise ValueError("MAX_RETRIES must be >= 0")
    if MAX_RETRIES > 10:
        raise ValueError("MAX_RETRIES should be <= 10 to avoid long waits")
    if INITIAL_BACKOFF_SECONDS <= 0:
        raise ValueError("INITIAL_BACKOFF_SECONDS must be > 0")
    if MAX_BACKOFF_SECONDS <= 0:
        raise ValueError("MAX_BACKOFF_SECONDS must be > 0")
    if INITIAL_BACKOFF_SECONDS > MAX_BACKOFF_SECONDS:
        raise ValueError("INITIAL_BACKOFF_SECONDS must be <= MAX_BACKOFF_SECONDS")
    if BACKOFF_MULTIPLIER <= 0:
        raise ValueError("BACKOFF_MULTIPLIER must be > 0")
    return True

# Validation
def validate_config():
    """Validate required configuration."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in environment variables")
    return True
