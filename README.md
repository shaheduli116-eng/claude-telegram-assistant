# 💬 Claude Telegram Assistant

> An AI customer-support bot for **Telegram**, powered by **Claude AI**. It answers FAQs, prices and opening hours from your own business info, 24/7, in the customer's language.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Telegram](https://img.shields.io/badge/Telegram-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)
![Claude](https://img.shields.io/badge/Claude%20AI-D97757?style=for-the-badge&logo=anthropic&logoColor=white)

---

## 💡 Why

Small businesses get the same questions all day: *"What are your prices?"*, *"Are you open Friday?"*, *"How do I book?"*. This bot answers them instantly, so the team only handles real bookings.

## ✨ Features

- 🧠 **Answers from your own knowledge base**: edit [`knowledge.md`](knowledge.md), no code changes needed
- 🌍 **Replies in the customer's language** (English, বাংলা, and more)
- 🗂️ **Remembers the conversation** per chat (`/reset` to clear)
- 🙋 **Hands off to a human** when it doesn't know the answer, instead of making things up
- 🛡️ **Error handling** for rate limits and connection issues, plus automatic **model fallbacks**
- ⚡ Low-effort mode for fast, cheap chat replies

## 🔄 How it works

```text
 Customer on Telegram
        │  "How much is teeth whitening?"
        ▼
 ┌─────────────────┐    history + knowledge.md    ┌──────────────┐
 │  bot.py         │ ───────────────────────────▶ │  Claude API  │
 │  (polling)      │ ◀─────────────────────────── │              │
 └─────────────────┘        "It's 12,000 BDT…"    └──────────────┘
        │
        ▼
 Reply sent in seconds ✅
```

## 🚀 Quick start

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy its token.
2. Get an API key from the [Claude Console](https://platform.claude.com/).
3. Install and run:

```bash
git clone https://github.com/shaheduli116-eng/claude-telegram-assistant.git
cd claude-telegram-assistant
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then add your tokens
python bot.py
```

4. Open your bot in Telegram and say hi 👋

## 🛠️ Customize for a client

| What | Where |
|---|---|
| Business info, prices, FAQ | `knowledge.md` |
| Tone and rules | `SYSTEM_PROMPT` in `bot.py` |
| Model | `CLAUDE_MODEL` in `.env` |
| Memory length | `MAX_HISTORY_MESSAGES` in `.env` |

## 🔧 Ideas to extend

- Save bookings to **Google Sheets** or **Google Calendar**
- Forward "talk to a human" requests to the owner's Telegram
- Deploy 24/7 on **Railway**, **Render** or a small VPS with Docker

---

Built by **[Shahedul Islam](https://github.com/shaheduli116-eng)**, AI Automation Builder 🤖
