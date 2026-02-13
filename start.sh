#!/bin/bash
# AtlasWatch - Start Script

cd "$(dirname "$0")"
source venv/bin/activate

echo "🚀 Starting AtlasWatch..."
echo ""

# Initialize database if not exists
if [ ! -f "data/atlaswatch.db" ]; then
    echo "📊 Initializing database..."
    python src/database.py
fi

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "⏹  Shutting down AtlasWatch..."
    kill $SCHEDULER_PID $WEB_PID 2>/dev/null
    exit 0
}

trap cleanup INT TERM

# Start scheduler in background
echo "📡 Starting scheduler (checks every 15s)..."
python scheduler.py &
SCHEDULER_PID=$!

# Start web server in background
echo "🌐 Starting web server (http://localhost:8000)..."
python web_server.py &
WEB_PID=$!

echo ""
echo "✓ AtlasWatch is running!"
echo "  - Dashboard: http://localhost:8000"
echo "  - API: http://localhost:8000/api/stats"
echo ""
echo "Press Ctrl+C to stop"

# Wait for both processes
wait
