#!/usr/bin/env bash
# Start the Partnership CRM. Just run: ./start.sh
set -e
cd "$(dirname "$0")"

# Install dependencies if they're missing (first run)
if ! python3 -c "import flask" 2>/dev/null; then
  echo "Installing dependencies (first run only)..."
  pip install --user -r requirements.txt
fi

echo ""
echo "Starting Partnership CRM..."
echo "When it's ready, a popup will offer to open it in your browser."
echo "Sign in with username 'brennon' and password 'changeme'."
echo ""
echo "Press Ctrl+C to stop the server."
echo ""
python3 app.py
