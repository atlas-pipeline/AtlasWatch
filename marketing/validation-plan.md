# AtlasWatch - Validation Test Plan

## Goal
Validate demand for AtlasWatch uptime monitoring service before full development.

## Success Criteria (48-72 hours)
- **PASS:** ≥50 waitlist signups OR ≥3 founding member commitments
- **FAIL:** <20 signups AND 0 founding member interest

## Channels
1. **IndieHackers** - "Show IH" style post
2. **Reddit r/SideProject** - Short, direct post
3. **Personal Twitter/X** (if available)

## Assets Ready
- ✅ Landing page: http://localhost:8000 (deploy to public URL)
- ✅ Waitlist API: /api/waitlist (stores to JSON)
- ✅ Stats endpoint: /api/waitlist/count
- ✅ Marketing copy written

## Deployment Options

### Option 1: Railway/Render (Recommended)
```bash
# Railway
npm install -g @railway/cli
railway login
railway init
railway up

# Or Render
# Connect GitHub repo, auto-deploy
```

### Option 2: Current VPS (Fastest)
Use existing server, just expose port:
```bash
# Use tmux/screen to keep running
# Or systemd service
# Or reverse proxy via nginx
```

### Option 3: Static + Formspree
Host landing.html on Netlify/Vercel, use Formspree for form handling.

## Metrics to Track
- Waitlist signups (total)
- Founding member interest (manual tracking)
- Comments/engagement quality
- Traffic sources

## Next Steps if PASS
1. Set up Stripe for founding member billing
2. Finish dashboard
3. Add user auth
4. Launch to waitlist

## Next Steps if FAIL
1. Analyze feedback
2. Pivot to different niche or pricing
3. Consider different acquisition channels
