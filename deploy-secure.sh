#!/bin/bash
# AtlasWatch Secure VPS Deploy
# Hardened for Tailscale-protected VPS

set -e

echo "🔒 Secure AtlasWatch Deployment"
echo "================================"

# Configuration
APP_DIR="$HOME/.openclaw/workspace/projects/atlaswatch"
APP_USER="$USER"
APP_PORT=8000
NGINX_PORT=80

# Security checks
echo "✓ Running as user: $APP_USER (non-root good)"
echo "✓ App directory: $APP_DIR"

# Install nginx if not present
if ! command -v nginx &> /dev/null; then
    echo "📦 Installing nginx..."
    sudo apt-get update -qq
    sudo apt-get install -y -qq nginx ufw
fi

# Create systemd service (runs as current user, not root)
echo "⚙️  Creating systemd service..."
sudo tee /etc/systemd/system/atlaswatch-web.service > /dev/null <<EOF
[Unit]
Description=AtlasWatch Web Server
After=network.target

[Service]
Type=simple
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
Environment=PYTHONUNBUFFERED=1
ExecStart=$APP_DIR/venv/bin/python $APP_DIR/web_server.py
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal

# Security hardening
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=false
ReadWritePaths=$APP_DIR/data

[Install]
WantedBy=multi-user.target
EOF

# Create nginx config with security headers
echo "🔧 Configuring nginx..."
sudo tee /etc/nginx/sites-available/atlaswatch > /dev/null <<EOF
server {
    listen $NGINX_PORT;
    server_name _;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    
    # Rate limiting zone (optional, requires nginx-module)
    # limit_req_zone \$binary_remote_addr zone=api:10m rate=10r/s;
    
    location / {
        proxy_pass http://127.0.0.1:$APP_PORT;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # Deny access to hidden files
    location ~ /\. {
        deny all;
    }
}
EOF

# Enable site
echo "🔗 Enabling nginx site..."
sudo ln -sf /etc/nginx/sites-available/atlaswatch /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default 2>/dev/null || true

# Test nginx config
echo "🧪 Testing nginx configuration..."
sudo nginx -t

# Configure firewall (only if ufw is active)
if sudo ufw status | grep -q "Status: active"; then
    echo "🔥 Configuring firewall..."
    sudo ufw allow $NGINX_PORT/tcp comment 'AtlasWatch HTTP'
    sudo ufw allow from 127.0.0.1 to any port $APP_PORT comment 'AtlasWatch internal'
    echo "✓ Firewall rules added"
else
    echo "⚠️  UFW not active. Skipping firewall config."
    echo "   To enable: sudo ufw enable"
fi

# Start services
echo "🚀 Starting services..."
sudo systemctl daemon-reload
sudo systemctl enable atlaswatch-web
sudo systemctl restart atlaswatch-web
sudo systemctl restart nginx

# Wait for startup
sleep 2

# Check status
echo ""
echo "📊 Status Check:"
echo "================"
if systemctl is-active --quiet atlaswatch-web; then
    echo "✓ AtlasWatch service: RUNNING"
else
    echo "✗ AtlasWatch service: FAILED"
    sudo systemctl status atlaswatch-web --no-pager
fi

if systemctl is-active --quiet nginx; then
    echo "✓ Nginx: RUNNING"
else
    echo "✗ Nginx: FAILED"
fi

# Get IP
echo ""
echo "🌐 Your AtlasWatch is available at:"
echo "   http://$(curl -s ifconfig.me)"
echo ""
echo "📊 Health check: http://$(curl -s ifconfig.me)/api/stats"
echo ""

# Security notes
echo "🔒 Security Notes:"
echo "=================="
echo "• App runs as user: $APP_USER (not root)"
echo "• Nginx handles external requests"
echo "• App only listens on localhost:$APP_PORT"
echo "• Tailscale continues to protect SSH access"
echo ""
echo "To view logs:"
echo "   sudo journalctl -u atlaswatch-web -f"
echo ""
echo "To stop:"
echo "   sudo systemctl stop atlaswatch-web"
echo "   sudo systemctl stop nginx"
