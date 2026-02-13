#!/usr/bin/env python3
"""
AtlasWatch - Web API (FastAPI)
Dashboard and API endpoints
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from fastapi import FastAPI, HTTPException, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from database import MonitorDB, UserDB, AlertDB, get_db

app = FastAPI(title="AtlasWatch API", version="1.0.0")

# Mount static files
os.makedirs('web/static', exist_ok=True)
app.mount("/static", StaticFiles(directory="web/static"), name="static")

# Models
class MonitorCreate(BaseModel):
    name: str
    url: HttpUrl
    interval: int = 60
    expected_status: int = 200

class MonitorResponse(BaseModel):
    id: int
    name: str
    url: str
    last_status: str
    last_response_time_ms: Optional[int]
    last_checked_at: Optional[str]
    is_active: bool

# Web Routes
@app.get("/", response_class=HTMLResponse)
async def landing_page():
    """Serve landing page"""
    landing_path = os.path.join(os.path.dirname(__file__), 'web', 'landing.html')
    with open(landing_path, 'r') as f:
        return f.read()

@app.get("/app", response_class=HTMLResponse)
async def dashboard():
    """Main dashboard (for logged in users)"""
    return """
<!DOCTYPE html>
<html>
<head>
    <title>AtlasWatch Dashboard</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            line-height: 1.6;
            padding: 2rem;
        }
        h1 { color: #3b82f6; }
        .coming-soon { margin-top: 2rem; padding: 2rem; background: #1e293b; border-radius: 8px; }
    </style>
</head>
<body>
    <h1>◉ AtlasWatch Dashboard</h1>
    <div class="coming-soon">
        <h2>Dashboard Coming Soon</h2>
        <p>The full dashboard is under development.</p>
        <p>API is available at <code>/api/</code></p>
    </div>
</body>
</html>
    """

# API Routes
@app.get("/api/monitors", response_model=List[MonitorResponse])
async def list_monitors(user_id: int = 1):
    """List all monitors for a user"""
    with get_db() as conn:
        cursor = conn.execute(
            "SELECT * FROM monitors WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        monitors = [dict(row) for row in cursor.fetchall()]
    return monitors

@app.post("/api/monitors", response_model=MonitorResponse)
async def create_monitor(monitor: MonitorCreate, user_id: int = 1):
    """Create a new monitor"""
    monitor_id = MonitorDB.create_monitor(
        user_id=user_id,
        name=monitor.name,
        url=str(monitor.url),
        interval=monitor.interval,
        expected_status=monitor.expected_status
    )
    
    # Return created monitor
    with get_db() as conn:
        cursor = conn.execute("SELECT * FROM monitors WHERE id = ?", (monitor_id,))
        return dict(cursor.fetchone())

@app.get("/api/monitors/{monitor_id}")
async def get_monitor(monitor_id: int):
    """Get monitor details"""
    with get_db() as conn:
        cursor = conn.execute("SELECT * FROM monitors WHERE id = ?", (monitor_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Monitor not found")
        return dict(row)

@app.get("/api/monitors/{monitor_id}/history")
async def get_monitor_history(monitor_id: int, limit: int = 100):
    """Get check history for a monitor"""
    with get_db() as conn:
        cursor = conn.execute(
            """SELECT * FROM check_results 
               WHERE monitor_id = ? 
               ORDER BY checked_at DESC 
               LIMIT ?""",
            (monitor_id, limit)
        )
        return [dict(row) for row in cursor.fetchall()]

@app.delete("/api/monitors/{monitor_id}")
async def delete_monitor(monitor_id: int):
    """Delete a monitor"""
    with get_db() as conn:
        conn.execute("UPDATE monitors SET is_active = 0 WHERE id = ?", (monitor_id,))
        conn.commit()
    return {"message": "Monitor deleted"}

# Waitlist endpoint
class WaitlistEntry(BaseModel):
    email: str
    telegram: Optional[str] = None
    use_case: Optional[str] = None
    plan: str = "pro"  # free, pro, business

@app.post("/api/waitlist")
async def join_waitlist(entry: WaitlistEntry):
    """Add email to waitlist"""
    import json
    from datetime import datetime
    
    waitlist_file = "data/waitlist.json"
    
    # Load existing waitlist
    waitlist = []
    if os.path.exists(waitlist_file):
        with open(waitlist_file, 'r') as f:
            waitlist = json.load(f)
    
    # Check for duplicates
    if any(w['email'] == entry.email for w in waitlist):
        return {"message": "You're already on the waitlist!", "position": None}
    
    # Add new entry
    waitlist.append({
        "email": entry.email,
        "telegram": entry.telegram,
        "use_case": entry.use_case,
        "plan": entry.plan,
        "joined_at": datetime.now().isoformat(),
        "source": "landing_page"
    })
    
    # Save
    with open(waitlist_file, 'w') as f:
        json.dump(waitlist, f, indent=2)
    
    position = len(waitlist)
    print(f"📝 New waitlist signup: {entry.email} (position #{position})")
    
    return {
        "message": "Thanks for joining!",
        "position": position,
        "total_signups": position
    }

@app.get("/api/waitlist/count")
async def waitlist_count():
    """Get waitlist stats"""
    import json
    waitlist_file = "data/waitlist.json"
    
    if not os.path.exists(waitlist_file):
        return {"total": 0, "founding_spots_remaining": 10}
    
    with open(waitlist_file, 'r') as f:
        waitlist = json.load(f)
    
    founding = sum(1 for w in waitlist if w.get('founding_member'))
    
    return {
        "total": len(waitlist),
        "founding_spots_remaining": max(0, 10 - founding)
    }

@app.get("/api/stats")
async def get_stats():
    """Get overall stats"""
    with get_db() as conn:
        total_monitors = conn.execute(
            "SELECT COUNT(*) FROM monitors WHERE is_active = 1"
        ).fetchone()[0]
        
        up_monitors = conn.execute(
            "SELECT COUNT(*) FROM monitors WHERE is_active = 1 AND last_status = 'up'"
        ).fetchone()[0]
        
        down_monitors = conn.execute(
            "SELECT COUNT(*) FROM monitors WHERE is_active = 1 AND last_status = 'down'"
        ).fetchone()[0]
        
        total_checks = conn.execute("SELECT COUNT(*) FROM check_results").fetchone()[0]
    
    return {
        "total_monitors": total_monitors,
        "up": up_monitors,
        "down": down_monitors,
        "unknown": total_monitors - up_monitors - down_monitors,
        "total_checks": total_checks
    }

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
