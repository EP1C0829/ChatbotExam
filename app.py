"""
app.py — Entry point for the DCBSD Assistant bot.
Starts an aiohttp web server that listens for Bot Framework messages.
"""

import sys
import traceback
from aiohttp import web
from aiohttp.web import Request, Response

from botbuilder.core import (
    BotFrameworkAdapter,
    BotFrameworkAdapterSettings,
    TurnContext,
)
from botbuilder.schema import Activity

from bot import DCBSDBot
from config import APP_ID, APP_PASSWORD, PORT

# ── Adapter setup ──
# The adapter handles communication between the Bot Framework channel and the bot.
SETTINGS = BotFrameworkAdapterSettings(APP_ID, APP_PASSWORD)
ADAPTER = BotFrameworkAdapter(SETTINGS)


# ── Error handler ──
# Catches unhandled errors so the bot can inform the user instead of crashing silently.
async def on_error(context: TurnContext, error: Exception):
    print(f"\n [on_turn_error] unhandled error: {error}", file=sys.stderr)
    traceback.print_exc()
    await context.send_activity("Oops, something went wrong on my end. Try again in a bit!")


ADAPTER.on_turn_error = on_error

# ── Bot instance ──
BOT = DCBSDBot()


# ── Message endpoint ──
# The Bot Framework Emulator (or any channel) sends POST requests here.
async def messages(req: Request) -> Response:
    if req.content_type == "application/json":
        body = await req.json()
    else:
        return Response(status=415)

    activity = Activity().deserialize(body)
    auth_header = req.headers.get("Authorization", "")

    response = await ADAPTER.process_activity(activity, auth_header, BOT.on_turn)
    if response:
        return Response(body=response.body, status=response.status)
    return Response(status=201)


# ── Start the server ──
APP = web.Application()
APP.router.add_post("/api/messages", messages)

if __name__ == "__main__":
    print(f"DCBSD Assistant is running on http://localhost:{PORT}/api/messages")
    print("Open Bot Framework Emulator and connect to the URL above.")
    web.run_app(APP, host="localhost", port=PORT)
