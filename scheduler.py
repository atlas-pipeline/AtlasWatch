#!/usr/bin/env python3
"""
AtlasWatch - Scheduler
Runs monitoring checks on interval
"""

import asyncio
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from monitor import MonitorEngine
from telegram_bot import alerter, send_alert
from database import AlertDB

# Check interval (seconds)
CHECK_INTERVAL = 15  # Check all monitors every 15 seconds

class AtlasWatchScheduler:
    """Main scheduler for running checks"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.engine: MonitorEngine = None
        self.running = False
    
    async def run_check_cycle(self):
        """Run one cycle of checks for all monitors"""
        try:
            results = await self.engine.run_checks()
            
            # Process alerts for state changes
            for result in results:
                if result.get('is_state_change'):
                    print(f"State change detected: {result['monitor_name']} is {result['alert_triggered']}")
                    
                    # Send Telegram alert
                    await send_alert(result)
                    
                    # Record in database
                    if result['alert_triggered'] == 'down':
                        AlertDB.create_alert(
                            monitor_id=result['monitor_id'],
                            alert_type='down',
                            message=f"{result['monitor_name']} is down: {result.get('error_message')}"
                        )
                        # Create incident
                        AlertDB.create_incident(
                            monitor_id=result['monitor_id'],
                            description=f"Down: {result.get('error_message')}"
                        )
                    else:
                        AlertDB.create_alert(
                            monitor_id=result['monitor_id'],
                            alert_type='up',
                            message=f"{result['monitor_name']} is back up"
                        )
                        # Resolve open incident
                        # (would need to look up open incident ID)
            
            print(f"✓ Completed check cycle: {len(results)} monitors checked")
            
        except Exception as e:
            print(f"Error in check cycle: {e}")
    
    async def start(self):
        """Start the scheduler"""
        print("🚀 Starting AtlasWatch Scheduler...")
        
        # Initialize monitoring engine
        self.engine = MonitorEngine()
        await self.engine.__aenter__()
        
        # Initialize Telegram bot
        await alerter.initialize()
        
        # Schedule checks
        self.scheduler.add_job(
            self.run_check_cycle,
            trigger=IntervalTrigger(seconds=CHECK_INTERVAL),
            id='monitor_check',
            replace_existing=True
        )
        
        self.scheduler.start()
        self.running = True
        
        print(f"✓ Scheduler running (checking every {CHECK_INTERVAL}s)")
        print("Press Ctrl+C to stop")
        
        # Keep running
        try:
            while self.running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("\n⏹  Shutting down...")
            await self.stop()
    
    async def stop(self):
        """Stop the scheduler"""
        self.running = False
        self.scheduler.shutdown()
        await self.engine.__aexit__(None, None, None)
        await alerter.close()
        print("✓ Scheduler stopped")

if __name__ == '__main__':
    # Initialize database on first run
    from database import init_db
    if not os.path.exists('/home/atlas/.openclaw/workspace/projects/atlaswatch/data/atlaswatch.db'):
        print("Initializing database...")
        init_db()
    
    scheduler = AtlasWatchScheduler()
    asyncio.run(scheduler.start())
