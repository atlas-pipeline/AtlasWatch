#!/usr/bin/env python3
"""
AtlasWatch - Core Monitoring Engine
Checks HTTP endpoints and triggers alerts
"""

import asyncio
import aiohttp
import time
from typing import Dict, Any, Optional
from database import MonitorDB, AlertDB

class MonitorEngine:
    """HTTP monitoring engine"""
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.timeout = aiohttp.ClientTimeout(total=30)  # 30 second timeout
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def check_url(self, url: str, method: str = 'GET', 
                       expected_status: int = 200) -> Dict[str, Any]:
        """
        Check a single URL and return result
        Returns: {
            'status': 'up' | 'down',
            'response_time_ms': int,
            'status_code': int | None,
            'error_message': str | None
        }
        """
        start_time = time.time()
        
        try:
            async with self.session.request(method, url) as response:
                elapsed_ms = int((time.time() - start_time) * 1000)
                
                # Consider 2xx and 3xx as up
                is_up = 200 <= response.status < 400
                
                return {
                    'status': 'up' if is_up else 'down',
                    'response_time_ms': elapsed_ms,
                    'status_code': response.status,
                    'error_message': None if is_up else f'Unexpected status: {response.status}'
                }
                
        except asyncio.TimeoutError:
            return {
                'status': 'down',
                'response_time_ms': 30000,
                'status_code': None,
                'error_message': 'Request timeout (30s)'
            }
        except aiohttp.ClientError as e:
            return {
                'status': 'down',
                'response_time_ms': int((time.time() - start_time) * 1000),
                'status_code': None,
                'error_message': f'Connection error: {str(e)}'
            }
        except Exception as e:
            return {
                'status': 'down',
                'response_time_ms': 0,
                'status_code': None,
                'error_message': f'Error: {str(e)}'
            }
    
    async def check_monitor(self, monitor: Dict[str, Any]) -> Dict[str, Any]:
        """Check a single monitor and handle state transitions"""
        result = await self.check_url(
            monitor['url'], 
            monitor.get('method', 'GET'),
            monitor.get('expected_status', 200)
        )
        
        monitor_id = monitor['id']
        previous_status = monitor.get('last_status', 'unknown')
        consecutive_failures = monitor.get('consecutive_failures', 0)
        
        # Update consecutive failures counter
        if result['status'] == 'down':
            consecutive_failures += 1
        else:
            consecutive_failures = 0
        
        # Determine if this is a state change (need 2 consecutive failures to trigger alert)
        is_state_change = False
        alert_triggered = None
        
        if result['status'] == 'down' and consecutive_failures >= 2 and previous_status != 'down':
            # Site is DOWN (confirmed after 2 failures)
            is_state_change = True
            alert_triggered = 'down'
            
        elif result['status'] == 'up' and previous_status == 'down':
            # Site is back UP
            is_state_change = True
            alert_triggered = 'up'
        
        # Update database
        MonitorDB.update_monitor_status(
            monitor_id=monitor_id,
            status=result['status'],
            response_time_ms=result['response_time_ms'],
            consecutive_failures=consecutive_failures
        )
        
        # Record check result
        MonitorDB.record_check_result(
            monitor_id=monitor_id,
            status=result['status'],
            response_time_ms=result['response_time_ms'],
            status_code=result['status_code'],
            error_message=result['error_message']
        )
        
        return {
            **result,
            'monitor_id': monitor_id,
            'is_state_change': is_state_change,
            'alert_triggered': alert_triggered,
            'consecutive_failures': consecutive_failures,
            'user_telegram_chat_id': monitor.get('telegram_chat_id'),
            'monitor_name': monitor.get('name'),
            'monitor_url': monitor['url']
        }
    
    async def run_checks(self):
        """Run checks for all active monitors"""
        monitors = MonitorDB.get_active_monitors()
        
        if not monitors:
            print("No active monitors to check")
            return []
        
        print(f"Checking {len(monitors)} monitors...")
        
        # Check all monitors concurrently
        tasks = [self.check_monitor(m) for m in monitors]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions
        valid_results = []
        for r in results:
            if isinstance(r, Exception):
                print(f"Error checking monitor: {r}")
            else:
                valid_results.append(r)
        
        return valid_results

async def test_monitor():
    """Test the monitoring engine"""
    from database import init_db, UserDB, MonitorDB
    
    # Initialize database
    init_db()
    
    # Create test user and monitor
    user_id = UserDB.create_user("test@atlaswatch.local", plan="pro")
    monitor_id = MonitorDB.create_monitor(
        user_id=user_id,
        name="Google Test",
        url="https://www.google.com",
        interval=60
    )
    
    print(f"Created test user {user_id} and monitor {monitor_id}")
    
    # Run check
    async with MonitorEngine() as engine:
        monitors = MonitorDB.get_active_monitors()
        result = await engine.check_monitor(monitors[0])
        print(f"Check result: {result}")

if __name__ == '__main__':
    asyncio.run(test_monitor())
