#!/bin/bash

# Set up environment for cron job
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
export HOME="/Users/gunay"

# Change to the project directory
cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
fi

# Function to send notification
send_notification() {
    local message="$1"
    local title="$2"
    
    # macOS notification
    if command -v osascript &> /dev/null; then
        osascript -e "display notification \"$message\" with title \"$title\""
    fi
    
    # Also log the notification
    echo "$(date): $title - $message" >> logs/daily_run.log
}

# Start notification
send_notification "Starting daily horoscope generation..." "Moon Zodiac Daily"

# Create logs directory if it doesn't exist
mkdir -p logs

# Run the Python script and capture all output
echo "$(date): Starting daily horoscope generation" >> logs/daily_run.log
echo "==========================================" >> logs/daily_run.log

# Use python3 if python is not available
PYTHON_CMD="python"
if ! command -v python &> /dev/null; then
    PYTHON_CMD="python3"
fi

if $PYTHON_CMD main.py 2>&1 | tee -a logs/daily_run.log; then
    # Success notification
    send_notification "Daily horoscope video created successfully! 🎉" "Moon Zodiac Daily"
    echo "$(date): Daily horoscope generation completed successfully" >> logs/daily_run.log
else
    # Error notification
    send_notification "Error occurred during horoscope generation. Check logs." "Moon Zodiac Daily - ERROR"
    echo "$(date): Daily horoscope generation failed" >> logs/daily_run.log
    exit 1
fi

echo "==========================================" >> logs/daily_run.log 