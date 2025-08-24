#!/bin/bash

# Enhanced notification script for moon-zodiac-daily
# Supports multiple notification methods

# Configuration
NOTIFICATION_METHODS=("macos")  # Add more as needed
EMAIL_TO=""  # Set your email for email notifications
SLACK_WEBHOOK=""  # Set your Slack webhook URL

# Function to send macOS notification
send_macos_notification() {
    local message="$1"
    local title="$2"
    
    if command -v osascript &> /dev/null; then
        osascript -e "display notification \"$message\" with title \"$title\""
    fi
}

# Function to send email notification
send_email_notification() {
    local message="$1"
    local subject="$2"
    
    if [[ -n "$EMAIL_TO" ]] && command -v mail &> /dev/null; then
        echo "$message" | mail -s "$subject" "$EMAIL_TO"
    fi
}

# Function to send Slack notification
send_slack_notification() {
    local message="$1"
    
    if [[ -n "$SLACK_WEBHOOK" ]] && command -v curl &> /dev/null; then
        curl -X POST -H 'Content-type: application/json' \
            --data "{\"text\":\"$message\"}" \
            "$SLACK_WEBHOOK"
    fi
}

# Main notification function
send_notification() {
    local message="$1"
    local title="$2"
    
    # Log the notification
    echo "$(date): $title - $message" >> logs/daily_run.log
    
    # Send via configured methods
    for method in "${NOTIFICATION_METHODS[@]}"; do
        case $method in
            "macos")
                send_macos_notification "$message" "$title"
                ;;
            "email")
                send_email_notification "$message" "$title"
                ;;
            "slack")
                send_slack_notification "$message"
                ;;
        esac
    done
}

# Usage examples:
# send_notification "Starting daily horoscope generation..." "Moon Zodiac Daily"
# send_notification "Daily horoscope video created successfully! 🎉" "Moon Zodiac Daily"
# send_notification "Error occurred during horoscope generation. Check logs." "Moon Zodiac Daily - ERROR" 