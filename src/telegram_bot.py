#!/usr/bin/env python3
"""
AtlasWatch - Telegram Alert Bot
"""

import os
from typing import Optional
from telegram import Bot
from telegram.constants import ParseMode
import asyncio

# Load from environment or config
TELEGRAM_BOT_TOKEN = os.getenv('ATLASWATCH_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')

class TelegramAlerter:
    """Send alerts via Telegram"""
    
    def __init__(self, token: Optional[str] = None):
        self.token = token or TELEGRAM_BOT_TOKEN
        self.bot: Optional[Bot] = None
        self._initialized = False
    
    async def initialize(self):
        """Initialize the bot"""
        if self.token == 'YOUR_BOT_TOKEN_HERE':
            print("⚠️  Warning: No Telegram bot token configured")
            self._initialized = False
            return False
        
        try:
            self.bot = Bot(token=self.token)
            me = await self.bot.get_me()
            print(f"✓ Telegram bot initialized: @{me.username}")
            self._initialized = True
            return True
        except Exception as e:
            print(f"✗ Failed to initialize Telegram bot: {e}")
            self._initialized = False
            return False
    
    async def send_down_alert(self, chat_id: str, monitor_name: str, 
                              url: str, error_message: str, 
                              response_time_ms: int) -> bool:
        """Send 'site is down' alert"""
        if not self._initialized:
            print(f"[MOCK] Would send DOWN alert to {chat_id}: {monitor_name}")
            return True
        
        message = f"""🚨 <b>ATLASWATCH ALERT</b>

<b>{monitor_name}</b> is <b>DOWN</b> ❌

🔗 URL: <code>{url}</code>
⏱ Response time: {response_time_ms}ms
❗ Error: {error_message}

Checking again in 15 seconds..."""
        
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=message,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True
            )
            return True
        except Exception as e:
            print(f"Failed to send alert: {e}")
            return False
    
    async def send_up_alert(self, chat_id: str, monitor_name: str, 
                           url: str, downtime_seconds: int) -> bool:
        """Send 'site is back up' alert"""
        if not self._initialized:
            print(f"[MOCK] Would send UP alert to {chat_id}: {monitor_name}")
            return True
        
        minutes = downtime_seconds // 60
        seconds = downtime_seconds % 60
        duration = f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"
        
        message = f"""✅ <b>ATLASWATCH RECOVERY</b>

<b>{monitor_name}</b> is <b>BACK UP</b> ✓

🔗 URL: <code>{url}</code>
⏱ Downtime: {duration}

All systems operational."""
        
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=message,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True
            )
            return True
        except Exception as e:
            print(f"Failed to send recovery alert: {e}")
            return False
    
    async def send_welcome(self, chat_id: str, user_name: str) -> bool:
        """Send welcome message to new user"""
        if not self._initialized:
            return True
        
        message = f"""👋 Welcome to AtlasWatch, {user_name}!

I'll notify you immediately when your websites go down or come back up.

<b>Quick commands:</b>
/status - Check all your monitors
/add [name] [url] - Add a new monitor
/help - Show all commands

Your first monitor is on us (free tier)."""
        
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=message,
                parse_mode=ParseMode.HTML
            )
            return True
        except Exception as e:
            print(f"Failed to send welcome: {e}")
            return False
    
    async def close(self):
        """Cleanup"""
        if self.bot:
            await self.bot.session.close()

# Global alerter instance
alerter = TelegramAlerter()

async def send_alert(check_result: dict):
    """Send alert based on check result"""
    alert_type = check_result.get('alert_triggered')
    chat_id = check_result.get('user_telegram_chat_id')
    
    if not chat_id or not alert_type:
        return
    
    await alerter.initialize()
    
    if alert_type == 'down':
        await alerter.send_down_alert(
            chat_id=chat_id,
            monitor_name=check_result['monitor_name'],
            url=check_result['monitor_url'],
            error_message=check_result.get('error_message', 'Unknown error'),
            response_time_ms=check_result['response_time_ms']
        )
    elif alert_type == 'up':
        # Calculate downtime from incident record
        await alerter.send_up_alert(
            chat_id=chat_id,
            monitor_name=check_result['monitor_name'],
            url=check_result['monitor_url'],
            downtime_seconds=60  # Placeholder - would calculate from incident
        )

if __name__ == '__main__':
    # Test
    async def test():
        await alerter.initialize()
        if alerter._initialized:
            await alerter.send_welcome("YOUR_CHAT_ID", "Test User")
    
    asyncio.run(test())
