import json
import os
import re
import copy

from botbuilder.core import ActivityHandler, TurnContext, CardFactory, MessageFactory


# ── Helper: load a card JSON file from the cards/ folder ──
def load_card(filename: str) -> dict:
    path = os.path.join(os.path.dirname(__file__), "cards", filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class DCBSDBot(ActivityHandler):
    """
    DCBSD Assistant — collects Name, Mobile, and Address from the user
    using Adaptive Cards, validates the mobile number, and displays a summary.
    """

    # ── When a new user joins the conversation ──
    async def on_members_added_activity(self, members_added, turn_context: TurnContext):
        for member in members_added:
            # Don't greet the bot itself
            if member.id != turn_context.activity.recipient.id:
                await self._send_welcome_card(turn_context)

    # ── Handle every incoming message / card submit ──
    async def on_message_activity(self, turn_context: TurnContext):
        # Adaptive Card submissions come through activity.value (dict)
        data = turn_context.activity.value

        if data:
            action = data.get("action", "")

            # User clicked "Let's get started" on the welcome card
            if action == "start":
                await self._send_form_card(turn_context)

            # User submitted the form
            elif action == "submit_form":
                await self._handle_form_submission(turn_context, data)

            # User confirmed "Yes, looks good!"
            elif action == "confirm_yes":
                name = data.get("name", "friend")
                await turn_context.send_activity(
                    MessageFactory.text(f"You're all set! Thanks {name}! Have a great day.")
                )

            # User clicked "No, let me fix it"
            elif action == "confirm_no":
                # Attempt to pre-fill the form with previously submitted data
                await self._send_form_card(
                    turn_context,
                    prefill_name=data.get("name", ""),
                    prefill_mobile=data.get("mobile", ""),
                    prefill_address=data.get("address", ""),
                )
        else:
            # Plain text message — nudge the user to use the card buttons
            await turn_context.send_activity(
                MessageFactory.text(
                    "Hey! Just tap the buttons or fill in the card above to get going. "
                    "I work best with those!"
                )
            )

    # ── Send the Welcome Adaptive Card ──
    async def _send_welcome_card(self, turn_context: TurnContext):
        card = load_card("welcome_card.json")
        attachment = CardFactory.adaptive_card(card)
        await turn_context.send_activity(MessageFactory.attachment(attachment))

    # ── Send the Form Adaptive Card (with optional pre-fill) ──
    async def _send_form_card(
        self,
        turn_context: TurnContext,
        prefill_name: str = "",
        prefill_mobile: str = "",
        prefill_address: str = "",
    ):
        card = load_card("form_card.json")

        # Attempt to pre-fill values by setting the "value" property on each input
        # NOTE: Adaptive Cards in Bot Framework Emulator may not render pre-filled
        # values for Input.Text fields. This is a known limitation of the Emulator.
        if prefill_name or prefill_mobile or prefill_address:
            card = copy.deepcopy(card)
            for element in card.get("body", []):
                if element.get("type") == "Input.Text":
                    input_id = element.get("id", "")
                    if input_id == "name" and prefill_name:
                        element["value"] = prefill_name
                    elif input_id == "mobile" and prefill_mobile:
                        element["value"] = prefill_mobile
                    elif input_id == "address" and prefill_address:
                        element["value"] = prefill_address

        attachment = CardFactory.adaptive_card(card)
        await turn_context.send_activity(MessageFactory.attachment(attachment))

    # ── Handle form submission: validate mobile then show summary ──
    async def _handle_form_submission(self, turn_context: TurnContext, data: dict):
        name = data.get("name", "").strip()
        mobile = data.get("mobile", "").strip()
        address = data.get("address", "").strip()

        # Validate mobile number: must start with "09" and be exactly 11 digits
        if not self._is_valid_mobile(mobile):
            await turn_context.send_activity(
                MessageFactory.text(
                    f"Hmm, \"{mobile}\" doesn't look like a valid mobile number. "
                    "It should start with 09 and be exactly 11 digits (e.g. 09171234567). "
                    "Let's try again!"
                )
            )
            # Resend the form pre-filled so the user doesn't have to retype everything
            await self._send_form_card(
                turn_context,
                prefill_name=name,
                prefill_mobile=mobile,
                prefill_address=address,
            )
            return

        # Mobile is valid — send the summary card
        await self._send_summary_card(turn_context, name, mobile, address)

    # ── Send the Summary Adaptive Card with user data filled in ──
    async def _send_summary_card(
        self, turn_context: TurnContext, name: str, mobile: str, address: str
    ):
        card = load_card("summary_card.json")
        card_json = json.dumps(card)

        # Replace placeholders with actual user data
        card_json = card_json.replace("{name}", name)
        card_json = card_json.replace("{mobile}", mobile)
        card_json = card_json.replace("{address}", address)
        card = json.loads(card_json)

        # Embed user data into both confirm actions so we can access it later
        for action in card.get("actions", []):
            if action.get("type") == "Action.Submit":
                action["data"]["name"] = name
                action["data"]["mobile"] = mobile
                action["data"]["address"] = address

        attachment = CardFactory.adaptive_card(card)
        await turn_context.send_activity(MessageFactory.attachment(attachment))

    # ── Mobile number validation ──
    @staticmethod
    def _is_valid_mobile(mobile: str) -> bool:
        # Must be exactly 11 digits and start with "09"
        return bool(re.fullmatch(r"09\d{9}", mobile))
