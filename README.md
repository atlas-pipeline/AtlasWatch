# AtlasWatch

Simple uptime monitoring for indie hackers. Know your site is down before your customers do.

## Features

- ⚡ **15-second checks** from multiple locations
- 📱 **Telegram alerts** for instant notifications
- 📊 **Beautiful status pages** for public transparency
- 🔧 **Simple API** for automation
- 💰 **Affordable pricing** starting at $0

## Quick Start

```bash
# Install dependencies
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialize database
python src/database.py

# Start the services
./start.sh
```

The dashboard will be available at http://localhost:8000

## Project Structure

```
atlaswatch/
├── src/
│   ├── database.py       # Database operations
│   ├── monitor.py        # Core monitoring engine
│   └── telegram_bot.py   # Telegram alert bot
├── data/
│   ├── schema.sql        # Database schema
│   └── atlaswatch.db     # SQLite database
├── web/
│   └── static/           # Static assets
├── config/
│   └── .env.example      # Environment variables
├── scheduler.py          # Background monitoring scheduler
├── web_server.py         # FastAPI web server
└── start.sh              # Start all services
```

## API Endpoints

- `GET /` - Dashboard
- `GET /api/stats` - Overall statistics
- `GET /api/monitors` - List all monitors
- `POST /api/monitors` - Create new monitor
- `GET /api/monitors/{id}` - Get monitor details
- `GET /api/monitors/{id}/history` - Get check history
- `DELETE /api/monitors/{id}` - Delete monitor

## Environment Variables

Copy `config/.env.example` to `config/.env` and configure:

- `ATLASWATCH_BOT_TOKEN` - Telegram bot token from @BotFather
- `STRIPE_SECRET_KEY` - For payment processing (optional)

## License

MIT
