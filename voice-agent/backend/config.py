import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_env_variable(name, default=None, required=True):
    value = os.getenv(name, default)
    if required and value is None:
        raise ValueError(f"Missing required environment variable: {name}")
    return value

# API Keys
GOOGLE_API_KEY = get_env_variable("GOOGLE_API_KEY")
TAVILY_API_KEY = get_env_variable("TAVILY_API_KEY")

# Google Cloud Credentials
GOOGLE_APPLICATION_CREDENTIALS = get_env_variable("GOOGLE_APPLICATION_CREDENTIALS")

# Gmail OAuth
GMAIL_CLIENT_ID = get_env_variable("GMAIL_CLIENT_ID", required=False)
GMAIL_CLIENT_SECRET = get_env_variable("GMAIL_CLIENT_SECRET", required=False)

# App Config
HOST = get_env_variable("HOST", "0.0.0.0")
PORT = int(get_env_variable("PORT", 8000))
DEBUG = get_env_variable("DEBUG", "True").lower() == "true"
