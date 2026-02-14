# AtlasWatch Railway Deployment Guide

## Option 1: CLI Deployment (Recommended)

### Step 1: Login to Railway
```bash
railway login
```
This opens a browser window. Complete login there.

### Step 2: Initialize Project
```bash
cd ~/.openclaw/workspace/projects/atlaswatch
railway init
```
Choose:
- "Create new project" → Name it "atlaswatch"

### Step 3: Deploy
```bash
railway up --detach -m "AtlasWatch MVP deployment"
```

### Step 4: Get Domain
```bash
railway domain
```
Your site will be at: `https://atlaswatch-production.up.railway.app`

---

## Option 2: GitHub + Railway Dashboard (No CLI)

### Step 1: Push to GitHub
```bash
cd ~/.openclaw/workspace/projects/atlaswatch
git push origin main
```

### Step 2: Connect in Railway Dashboard
1. Go to https://railway.app/dashboard
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your `AtlasWatch` repository
4. Railway auto-detects Python and deploys

---

## What Gets Deployed

- **Web Server:** FastAPI app on port 8000
- **Database:** SQLite (persisted via Railway volumes)
- **Environment:** Python 3.12
- **URL:** `https://your-project-name.up.railway.app`

---

## Files Created for Deployment

| File | Purpose |
|------|---------|
| `Dockerfile` | Container build instructions |
| `docker-compose.yml` | Local development orchestration |
| `requirements.txt` | Python dependencies |
| `.railway.toml` | Railway-specific config (if needed) |

---

## Post-Deploy Configuration

### Add Environment Variables (if needed)
```bash
railway variables set ATLASWATCH_BOT_TOKEN=your_token_here
```

### View Logs
```bash
railway logs
```

### Custom Domain (optional)
```bash
railway domain add atlaswatch.yourdomain.com
```

---

## Troubleshooting

### Build Fails
```bash
railway up --ci -m "Debug deployment"
```
Shows build logs for debugging.

### Service Won't Start
Check logs: `railway logs`
Common issues:
- Port not set to 8000
- Missing requirements.txt
- Database permissions

### Database Lost on Deploy
Railway persists `/app/data` automatically if you use volumes.

---

## Local Testing (Before Deploy)

### Option A: Python directly
```bash
cd ~/.openclaw/workspace/projects/atlaswatch
source venv/bin/activate
python web_server.py
# Visit http://localhost:8000
```

### Option B: Docker Compose (if you have Docker)
```bash
cd ~/.openclaw/workspace/projects/atlaswatch
docker-compose up -d
# Visit http://localhost:8000
```

---

## Next Steps After Deploy

1. ✅ Get permanent URL from Railway
2. ✅ Update landing page with real URL
3. ✅ Post on IndieHackers with Railway URL
4. ✅ Monitor waitlist signups
5. ✅ Set up Telegram bot token in Railway env vars

---

*Generated after Docker skill installation*
