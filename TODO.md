# AtlasWatch - TODO & Status

## ✅ Completed
- [x] Database schema (users, monitors, check_results, alerts, incidents)
- [x] Database operations (MonitorDB, UserDB, AlertDB)
- [x] Core monitoring engine (async HTTP checker)
- [x] Telegram alerter (DOWN/UP alerts, welcome messages)
- [x] Scheduler (runs checks every 15s)
- [x] FastAPI web server
- [x] Landing page HTML/CSS
- [x] Waitlist API endpoint
- [x] Start script
- [x] Documentation (README)

## ⏳ In Progress / TODO

### MVP Completion
- [ ] User authentication (login/signup)
- [ ] Dashboard UI (list monitors, add new, view history)
- [ ] Stripe integration (payments)
- [ ] Status page generation (public pages)
- [ ] Email alerts (backup to Telegram)
- [ ] API documentation

### Validation Phase
- [ ] Deploy landing page to public URL
- [ ] Post on IndieHackers
- [ ] Post on Reddit r/SideProject
- [ ] Track signups for 48-72 hours
- [ ] Analyze results

### Production Readiness
- [ ] Systemd service for scheduler
- [ ] nginx reverse proxy
- [ ] SSL certificate (Let's Encrypt)
- [ ] Backup strategy
- [ ] Monitoring (dogfooding AtlasWatch)

## Blockers
- None currently

## Notes
- Test check against google.com: 118ms response time ✅
- Need Telegram bot token for real alerts (currently mock mode)
- Database: SQLite single file (simple but won't scale to 1000+ users)
