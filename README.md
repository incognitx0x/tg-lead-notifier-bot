# tg-lead-notifier-bot

Lightweight, zero-dependency Python starter for **Telegram lead capture, intake workflows, and webhook/API alerts**.

Built for fast client customization:
- Multi-step intake flow (`/start` -> collect name, requirement, budget -> forward structured lead card to admin/group chat)
- HTTP webhook receiver (`POST /notify`) to push real-time alerts from forms, Stripe/Razorpay, or cron scripts into Telegram
- Rate-limited, retry-safe Telegram Bot API client using Python standard library (`urllib.request`)

## Quick Start

```bash
cp .env.example .env
# Fill in TELEGRAM_BOT_TOKEN and ADMIN_CHAT_ID
python3 -m bot.main
```

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```
