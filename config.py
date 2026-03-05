import os

# Server configuration
PORT = 3978

# Bot Framework authentication (leave empty for local testing with Emulator)
APP_ID = os.environ.get("MicrosoftAppId", "")
APP_PASSWORD = os.environ.get("MicrosoftAppPassword", "")
