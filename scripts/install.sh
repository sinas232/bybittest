#!/usr/bin/env bash
# Telegram Selfbot / Midline Management — Ubuntu/Debian installer
# Usage: sudo bash scripts/install.sh
set -euo pipefail

APP_DIR="/opt/telegram-manager"
DATA_DIR="/var/lib/telegram-manager"
SERVICE_USER="telegram"

echo "==> Updating system"
apt-get update -y

echo "==> Installing Python 3.12 and PostgreSQL"
apt-get install -y python3.12 python3.12-venv python3-pip postgresql postgresql-client sqlite3

echo "==> Creating service user"
id -u "$SERVICE_USER" &>/dev/null || useradd --system --home /opt/telegram-manager --shell /usr/sbin/nologin "$SERVICE_USER"

echo "==> Setting up application directory"
mkdir -p "$APP_DIR" "$DATA_DIR"
cp -R ./* "$APP_DIR"/ 2>/dev/null || true
chown -R "$SERVICE_USER:$SERVICE_USER" "$APP_DIR" "$DATA_DIR"

echo "==> Creating virtual environment"
python3.12 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/pip" install --upgrade pip
"$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"

echo "==> Configuring PostgreSQL"
sudo -u postgres psql <<'SQL'
CREATE USER telegram_manager WITH PASSWORD 'change-me-in-production';
CREATE DATABASE telegram_manager OWNER telegram_manager;
GRANT ALL PRIVILEGES ON DATABASE telegram_manager TO telegram_manager;
SQL

echo "==> Setting up .env"
if [ ! -f "$APP_DIR/.env" ]; then
  cp "$APP_DIR/.env.example" "$APP_DIR/.env"
  echo "  ⚠️  Edit $APP_DIR/.env before starting the service"
fi
chmod 600 "$APP_DIR/.env"

echo "==> Installing systemd unit"
cp "$APP_DIR/scripts/systemd/telegram-manager.service" /etc/systemd/system/
systemctl daemon-reload
systemctl enable telegram-manager.service

echo ""
echo "✅ Installation complete."
echo "   Next steps:"
echo "   1. Edit $APP_DIR/.env (BOT_TOKEN, ADMIN_ID, SESSION_SECRET)"
echo "   2. Run migrations:  sudo -u $SERVICE_USER bash -c 'cd $APP_DIR && .venv/bin/python -m app.cli migrate'"
echo "   3. Seed with sample data: sudo -u $SERVICE_USER bash -c 'cd $APP_DIR && .venv/bin/python -m app.cli seed'"
echo "   4. Start service:   sudo systemctl start telegram-manager"
