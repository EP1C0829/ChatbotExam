# DCBSD Assistant - Project Documentation

## Overview

This project is a chatbot simulation built for the DCBSD assignment. The bot uses the Azure Bot Framework SDK v4 for Python and communicates with the user through Microsoft Adaptive Cards. It collects the user's Name, Mobile Number, and Address, validates the mobile number, and displays a summary for confirmation.

## How It Was Built

### 1. Project Setup

- Created a Python virtual environment and installed the required packages: `botbuilder-core`, `botbuilder-dialogs`, `botbuilder-integration-aiohttp`, and `aiohttp`.
- Set up the project with a clean folder structure separating configuration, bot logic, server entry point, and Adaptive Card JSON files.

### 2. Configuration (`config.py`)

- Defines the server port (3978) and Bot Framework authentication credentials.
- App ID and Password are loaded from environment variables, left blank for local Emulator testing.

### 3. Web Server (`app.py`)

- Uses `aiohttp` to create an HTTP server that listens for POST requests at `/api/messages`.
- The `BotFrameworkAdapter` processes incoming activities and routes them to the bot.
- Includes a global error handler that logs errors and sends a friendly message to the user instead of crashing silently.

### 4. Bot Logic (`bot.py`)

- The `DCBSDBot` class extends `ActivityHandler` from the Bot Framework SDK.
- **`on_members_added_activity`** — Sends the Welcome Adaptive Card when a user first joins the conversation.
- **`on_message_activity`** — Routes all incoming messages based on the `action` field in the Adaptive Card submission data:
  - `start` — User clicked "Let's get started", sends the Form Card.
  - `submit_form` — User submitted the form, triggers validation.
  - `confirm_yes` — User confirmed the summary, sends a thank-you message.
  - `confirm_no` — User wants to edit, resends the form with pre-filled data.
- **Mobile validation** — Uses a regex pattern (`09\d{9}`) to ensure the number starts with "09" and is exactly 11 digits.
- **Plain text fallback** — If the user types a message instead of using the cards, the bot gently nudges them to use the card buttons.

### 5. Adaptive Cards (`cards/`)

Three Adaptive Card JSON files handle the UI:

- **`welcome_card.json`** — Displays a greeting and a "Let's get started" button.
- **`form_card.json`** — Contains input fields for Name, Mobile Number (single line), and Address (multiline), plus a Submit button.
- **`summary_card.json`** — Uses a `FactSet` to display the collected Name, Mobile, and Address in a clean layout, with "Yes, looks good!" and "No, let me fix it" buttons.

### 6. Conversation Flow

```
User joins conversation
    |
    v
[Welcome Card] — "Hey there! I'm the DCBSD Assistant"
    |
    v
User clicks "Let's get started"
    |
    v
[Form Card] — Name, Mobile, Address fields
    |
    v
User fills in and clicks Submit
    |
    v
Mobile validation check
    |
    ├── INVALID: Friendly error message + Form Card resent (pre-filled)
    |
    └── VALID:
         |
         v
    [Summary Card] — Displays all info + "Does this look right?"
         |
         ├── "No, let me fix it" → Form Card resent (pre-filled)
         |
         └── "Yes, looks good!" → "You're all set! Thanks [Name]!"
```

## Obstacles Encountered and Resolutions

### 1. Adaptive Cards Rendering Blank in Emulator

**Problem:** After clicking "Let's get started", the bot sent the Form Card but it rendered as a blank/empty message in the Bot Framework Emulator.

**Cause:** The Adaptive Cards were set to version `1.3`, which introduced `isRequired` and `errorMessage` properties on `Input.Text` fields. The Bot Framework Emulator's card renderer did not fully support these v1.3 features, causing the entire card to fail silently.

**Resolution:** Downgraded all three Adaptive Cards from version `1.3` to `1.2` and removed the `isRequired` and `errorMessage` properties from the form inputs. Mobile number validation is still enforced server-side in the bot logic, so this did not reduce functionality.

### 2. Pre-filling Form on Retry

**Problem:** When the user clicks "No, let me fix it" on the summary or fails mobile validation, ideally the form should be pre-filled with their previous input so they don't have to retype everything.

**Approach:** The bot sets the `value` property on each `Input.Text` element in the card JSON before sending it. This is the official Adaptive Cards approach for default values.

**Note:** Pre-fill behavior depends on the Emulator version and the Adaptive Cards renderer. Some versions of the Emulator may not display pre-filled values. In production channels (like Microsoft Teams), this works as expected.

## Testing

1. Run `python app.py` to start the bot server on `http://localhost:3978/api/messages`.
2. Open Bot Framework Emulator and connect to the URL above (leave App ID and Password blank).
3. The bot greets with the Welcome Card automatically.
4. Test the full flow: start → fill form → submit → verify summary → confirm.
5. Test validation by entering an invalid mobile number (e.g., "1234", "0812345678", "09abc").
6. Test the "No" confirmation path to verify the form is resent.
7. Test typing a plain text message to verify the fallback response.
