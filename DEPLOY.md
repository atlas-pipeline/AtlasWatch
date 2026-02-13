# AtlasWatch - One-Click Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/YOUR_USERNAME/atlaswatch)

## Quick Deploy Instructions

### Option 1: One-Click Deploy (Easiest)
1. Fork this repo to your GitHub account
2. Click the "Deploy to Render" button above
3. Sign in to Render (or create free account)
4. Done! Your app will be live in 2-3 minutes

### Option 2: Manual Deploy
1. Push this code to GitHub
2. Go to [dashboard.render.com](https://dashboard.render.com)
3. Click "New +" → "Web Service"
4. Connect your GitHub repo
5. Render will auto-detect settings from `render.yaml`

### After Deploy
- Your site will be at: `https://atlaswatch.onrender.com`
- Add your Telegram bot token in Render dashboard → Environment Variables
- Set `ATLASWATCH_BOT_TOKEN` = your token from @BotFather

### Getting a Telegram Bot Token
1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot`
3. Follow instructions
4. Copy the token and paste in Render dashboard

## Development

```bash
# Local development
pip install -r requirements.txt
python web_server.py

# Run scheduler (in another terminal)
python scheduler.py
```
