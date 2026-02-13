#!/bin/bash
# AtlasWatch Railway Deploy Script

cd "$(dirname "$0")"

echo "🚀 Deploying AtlasWatch to Railway..."

# Check if logged in
if ! railway whoami &>/dev/null; then
    echo "⚠️  Not logged in to Railway. Please login:"
    railway login
fi

# Check if project exists
if [ ! -f ".railway/config.json" ]; then
    echo "📦 Initializing Railway project..."
    railway init
fi

# Deploy
echo "📤 Deploying..."
railway up

# Get domain
echo ""
echo "✅ Deployment complete!"
echo ""
echo "Your app should be available at:"
railway domain
