#!/bin/bash
# AtlasWatch VPS Deploy with nginx

cd "$(dirname "$0")"

echo "🚀 Deploying AtlasWatch to current VPS..."

# Install dependencies
echo "📦 Installing dependencies..."
source venv/bin/activate
pip install -q -r requirements.txt

# Create systemd service
echo "⚙️  Creating systemd service..."
sudo tee /etc/systemd/system/atlaswatch-web.service > /dev/null <<EOF
[Unit]
Description=AtlasWatch Web Server
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
Environment=PATH=$(pwd)/venv/bin
ExecStart=$(pwd)/venv/bin/python $(pwd)/web_server.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Create nginx config
echo "🔧 Configuring nginx..."
sudo tee /etc/nginx/sites-available/atlaswatch > /dev/null <<EOF
server {
    listen 80;
    server_name _;  # Accept any hostname

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
    }
}
EOF

# Enable nginx config
sudo ln -sf /etc/nginx/sites-available/atlaswatch /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default 2>/dev/null

# Reload systemd and start services
echo "🔄 Starting services..."
sudo systemctl daemon-reload
sudo systemctl enable atlaswatch-web
sudo systemctl restart atlaswatch-web
sudo nginx -t && sudo systemctl restart nginx

# Get IP
echo ""
echo "✅ Deployment complete!"
echo ""
echo "🌐 Your AtlasWatch is available at:"
echo "   http://$(curl -s ifconfig.me)"
echo ""
echo "📊 Health check: http://$(curl -s ifconfig.me)/api/stats"
echo "📝 Waitlist: http://$(curl -s ifconfig.me)/"
echo ""
echo "To view logs:"
echo "   sudo journalctl -u atlaswatch-web -f"
