#!/bin/bash

# Get the absolute path to the project directory
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
PLIST_PATH="$PROJECT_DIR/com.moonzodiac.daily.plist"

echo "Setting up launchd service for moon-zodiac-daily..."
echo "Project directory: $PROJECT_DIR"
echo "Plist path: $PLIST_PATH"

# Update the plist file with the correct path
sed -i '' "s|/Users/gunay/Developer/moon-zodiac-daily|$PROJECT_DIR|g" "$PLIST_PATH"

echo ""
echo "Updated plist file with correct paths."
echo ""

# Load the service
echo "Loading launchd service..."
launchctl load "$PLIST_PATH"

if [ $? -eq 0 ]; then
    echo "✅ Launchd service successfully loaded!"
    echo ""
    echo "To check if the service is running:"
    echo "launchctl list | grep moonzodiac"
    echo ""
    echo "To unload the service later:"
    echo "launchctl unload $PLIST_PATH"
    echo ""
    echo "The script will run at 11:00 AM every day."
else
    echo "❌ Failed to load launchd service."
    echo "Please check the plist file and try again."
fi 