"""
Claude Telegram Assistant
-------------------------
A Telegram bot that answers customer questions with Claude AI, using your
own business info (FAQ, prices, hours) as its knowledge base.

Run:  python bot.py
"""

import logging
import os
from collections import defaultdict, deque
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("claude-telegram-assistant")

TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
MAX_HISTORY = int(os.getenv("MAX_HISTORY_MESSAGES", "20"))

# Business knowledge the bot answers from (edit knowledge.md for your client)
KNOWLEDGE = Path(__file__).with_name("knowledge.md").read_text(encoding="utf-8")

SYSTEM_PROMPT = f"""You are the friendly customer assistant for the business described below.
Answer only from this information. If you don't know something, say so and offer
to connect the customer with a human. Keep replies short and chat-friendly, and
reply in the same language the customer writes in.

<business_info>
{KNOWLEDGE}
</business_info>"""

# Reads ANTHROPIC_API_KEY from the environment
client = anthropic.AsyncAnthropic()

# Short per-chat memory so the conversation feels natural
history: dict[int, deque] = defaultdict(lambda: deque(maxlen=MAX_HISTORY))


async def ask_claude(chat_id: int, user_text: str) -> str:
    """Send the chat history plus the new message to Claude and return its reply."""
    history[chat_id].append({"role": "user", "content": user_text})

    response = await client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=list(history[chat_id]),
        output_config={"effort": "low"},  # fast, cheap replies for chat
        # If a request is declined, the API retries it on a fallback model
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )

    if response.stop_reason == "refusal":
        history[chat_id].pop()  # don't keep the declined turn
        return "Sorry, I can't help with that one. Let me connect you with a human. 🙏"

    reply = "".join(b.text for b in response.content if b.type == "text").strip()
    # Keep the full content so the conversation history stays valid
    history[chat_id].append({"role": "assistant", "content": response.content})
    return reply or "🤔 Could you rephrase that?"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "👋 Hi! I'm the AI assistant. Ask me anything about our services, "
        "prices or opening hours.\n\nType /reset to start a new conversation."
    )


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    history.pop(update.effective_chat.id, None)
    await update.message.reply_text("🧹 Conversation cleared. How can I help?")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)

    try:
        reply = await ask_claude(chat_id, update.message.text)
    except anthropic.RateLimitError:
        reply = "⏳ I'm getting a lot of messages right now. Please try again in a minute."
    except anthropic.APIStatusError as e:
        log.error("Claude API error %s: %s", e.status_code, e.message)
        reply = "⚠️ Something went wrong on my side. Please try again."
    except anthropic.APIConnectionError:
        log.exception("Could not reach the Claude API")
        reply = "⚠️ I can't connect right now. Please try again shortly."

    await update.message.reply_text(reply)


def main() -> None:
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    log.info("Bot is running with model %s. Press Ctrl+C to stop.", MODEL)
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
