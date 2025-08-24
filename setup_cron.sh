#!/bin/bash

# Get the absolute path to the project directory
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
SCRIPT_PATH="$PROJECT_DIR/run_daily.sh"

echo "Setting up daily cron job for moon-zodiac-daily..."
echo "Project directory: $PROJECT_DIR"
echo "Script path: $SCRIPT_PATH"

# Create the cron job entry
CRON_JOB="0 11 * * * $SCRIPT_PATH"

echo ""
echo "The following cron job will be added:"
echo "$CRON_JOB"
echo ""

# Check if the cron job already exists
if crontab -l 2>/dev/null | grep -q "$SCRIPT_PATH"; then
    echo "Cron job already exists. Removing old entry..."
    (crontab -l 2>/dev/null | grep -v "$SCRIPT_PATH") | crontab -
fi

# Add the new cron job
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✅ Cron job successfully added!"
echo ""
echo "To verify the cron job was added, run:"
echo "crontab -l"
echo ""
echo "To remove the cron job later, run:"
echo "crontab -e"
echo "Then delete the line with: $SCRIPT_PATH"
echo ""
echo "The script will run at 11:00 AM every day." 