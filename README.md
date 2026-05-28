<div align="center">

# SyncBot

**`$ rm -rf loneliness`**

*Know when your team is grinding. Sync up without the cringe.*

[![Telegram](https://img.shields.io/badge/Telegram-@sync__t3ma__bot-2CA5E0?style=flat-square&logo=telegram)](https://t.me/sync_t3ma_bot)
[![Live Demo](https://img.shields.io/badge/Live-SyncBot_Landing-00ff41?style=flat-square)](https://sync.temaprint.com)

<img src="sync.temaprint.com.png" alt="SyncBot Landing Page" width="100%">

</div>

---

## The Problem

Remote work broke something fundamental — knowing when your people are around.

You type *"anyone online?"* into a dead channel. You start coding at 2am alone. You schedule a call that nobody can make. Your Slack is 90% *"you around?"* and 10% actual work.

**We fixed this.**

---

## What SyncBot Does

SyncBot is a Telegram bot that gives your team **real-time presence awareness** — who's grinding, who's chilling, and when the perfect sync window opens. No corporate spyware. No KPI dashboards. Just vibes.

### 30-Second Onboarding

Five quick questions and you're in. No email. No password. No forms.

1. **Timezone** — auto-detected or pick yours
2. **Active hours** — morning, daytime, evening, or night owl
3. **Active days** — weekdays, weekends, or always shipping
4. **Ninja Turtle personality** — which turtle are you? (Leonardo = strategy, Donatello = tech, Michelangelo = creative, Raphael = execution, Splinter = mentor)
5. **Work style** — silent co-working, video brainstorm, casual chat, or accountability partner

Done. You're online.

### One-Tap Status

Four vibes. One tap. Your whole team knows.

| Status | What it means |
|--------|--------------|
| ⚡ Grinding | In the zone, shipping code |
| 🛋 Chilling | Around, taking it easy |
| ⏳ Later | Will be back |
| ❌ Offline | Not today |

### Sync Score™

Our algorithm crunches **timezones**, **active hours**, and **current status** to compute a 0.0–1.0 compatibility score. When it hits 0.87 — that's your window. The bot tells you.

### Sync Voting

Propose a sync → your team votes: **now**, **30 min**, **1 hour**, or **not today**. Everyone agrees? Call link drops instantly. Democracy actually works.

### Teams

Create a team, share invite links, set up call URLs. See who's in the zone. Or just work next to each other in silence — no judgement.

### Zero Surveillance

No tracking pixels. No manager dashboards. No productivity scores. Your data stays between you and your team. Period.

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Bot Framework | [aiogram](https://github.com/aiogram/aiogram) 3.x (async) |
| API | [FastAPI](https://fastapi.tiangolo.com/) |
| Database | PostgreSQL 16 + SQLAlchemy (async) |
| FSM Storage | Redis 7 |
| Landing | [Astro](https://astro.build) + Tailwind CSS |
| Deployment | Docker Compose |

---

## Quick Start

```bash
# Clone
git clone <repo-url>
cd syncbot

# Configure
cp .env.example .env
# Fill in your BOT_TOKEN and other settings

# Run
docker compose up -d
```

The bot starts polling Telegram and exposes a health endpoint at `http://localhost:8000/api/health`.

---

## Project Structure

```
syncbot/
├── app/                  # Bot & API
│   ├── bot/
│   │   ├── handlers/     # Command & callback handlers
│   │   ├── keyboards/    # Inline & reply keyboards
│   │   ├── middleware/    # Auth middleware
│   │   └── templates/    # All user-facing messages
│   ├── core/             # Sync Score algorithm, timezone utils
│   ├── db/               # Database session & base
│   ├── models/           # SQLAlchemy models
│   ├── repositories/     # Data access layer
│   ├── services/         # Business logic
│   └── main.py           # Entry point
├── landing/              # Astro static landing page
├── tests/
├── docker-compose.yml
├── Dockerfile
└── pyproject.toml
```

---

## Roadmap

- 🔥 **Streak system** — track consecutive grinding days
- 📬 **Daily digest** — morning team status + best sync window
- 🎯 **Instant sync** — find compatible strangers right now
- 🍅 **Pomodoro timer** — set grinding status with auto-expiry
- 📊 **Team stats** — weekly mini-dashboard with peak hours

---

## License

MIT

---

<div align="center">

*Made with caffeine & sleep deprivation by remote hackers*

[**Try SyncBot →**](https://t.me/sync_t3ma_bot)

</div>
