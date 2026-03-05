# DCBSD Assistant - Chatbot Simulation

A simple chatbot built with **Azure Bot Framework SDK v4 (Python)** that collects user information through **Microsoft Adaptive Cards** and validates input before confirming.

## Tech Stack

- Python
- Bot Framework SDK v4 (`botbuilder-core`, `botbuilder-dialogs`)
- aiohttp (web server)
- Bot Framework Emulator (for local testing)

## Project Structure

```
ChatbotExam/
├── app.py                  # Entry point — aiohttp web server
├── bot.py                  # Bot logic and conversation handling
├── config.py               # Configuration settings (port, app ID)
├── requirements.txt        # Python dependencies
├── cards/
│   ├── welcome_card.json   # Welcome Adaptive Card
│   ├── form_card.json      # Data collection form card
│   └── summary_card.json   # Summary display card
└── DOCUMENTATION.md        # Detailed write-up of the project
```

## How to Run

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the bot:**
   ```bash
   python app.py
   ```
   The server starts at `http://localhost:3978/api/messages`

4. **Connect with Bot Framework Emulator:**
   - Open Bot Framework Emulator
   - Click "Open Bot"
   - Bot URL: `http://localhost:3978/api/messages`
   - Leave Microsoft App ID and Password blank
   - Click Connect

## Features

- Welcome greeting via Adaptive Card
- Form-based data collection (Name, Mobile Number, Address)
- Mobile number validation (must start with "09", exactly 11 digits)
- Summary card displaying all collected information
- Confirmation flow with Yes/No options
- Pre-filled form on retry attempts
- Friendly error messages with conversational tone
- Fallback handling for plain text messages
