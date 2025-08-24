# Daily Scheduling Setup

This guide will help you set up your moon-zodiac-daily script to run automatically at 11:00 AM every day.

## Prerequisites

1. Make sure you have a `.env` file with your API keys:

   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
   VOICE_ID=your_turkish_voice_id_here
   ```

2. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

## Option 1: Cron Job (Recommended for most users)

### Setup

Run the setup script:

```bash
./setup_cron.sh
```

### Verification

Check if the cron job was added:

```bash
crontab -l
```

You should see a line like:

```
0 11 * * * /Users/gunay/Developer/moon-zodiac-daily/run_daily.sh
```

### Manual Testing

Test the script manually:

```bash
./run_daily.sh
```

### Management

- **View cron jobs**: `crontab -l`
- **Edit cron jobs**: `crontab -e`
- **Remove cron job**: Delete the line with `run_daily.sh` in the crontab editor

## Option 2: Launchd Service (macOS Native)

### Setup

Run the setup script:

```bash
./setup_launchd.sh
```

### Verification

Check if the service is loaded:

```bash
launchctl list | grep moonzodiac
```

### Management

- **Check service status**: `launchctl list | grep moonzodiac`
- **Unload service**: `launchctl unload com.moonzodiac.daily.plist`
- **Reload service**: `launchctl load com.moonzodiac.daily.plist`

## Notifications

The script will send notifications when it starts and completes:

### macOS Notifications

- **Start notification**: "Starting daily horoscope generation..."
- **Success notification**: "Daily horoscope video created successfully! 🎉"
- **Error notification**: "Error occurred during horoscope generation. Check logs."

### Additional Notification Methods

You can configure additional notification methods by editing `notify.sh`:

- **Email notifications**: Set `EMAIL_TO` variable
- **Slack notifications**: Set `SLACK_WEBHOOK` variable
- **Custom methods**: Add your own notification functions

## Logs

The script will create logs in the `logs/` directory:

- `daily_run.log` - General execution logs and notifications
- `launchd.log` - Launchd service output (if using Option 2)
- `launchd_error.log` - Launchd service errors (if using Option 2)

## Troubleshooting

### Common Issues

1. **Script doesn't run**: Check if the cron job or launchd service is properly configured
2. **Permission denied**: Make sure the scripts are executable (`chmod +x *.sh`)
3. **API errors**: Verify your `.env` file has correct API keys
4. **Python not found**: Make sure you're using the correct Python environment

### Debugging

1. **Test manually first**:

   ```bash
   ./run_daily.sh
   ```

2. **Check logs**:

   ```bash
   tail -f logs/daily_run.log
   ```

3. **Check cron logs** (if using cron):
   ```bash
   grep CRON /var/log/syslog
   ```

## Time Zone

The script will run at 11:00 AM in your system's local time zone. Make sure your system time is set correctly.

## Stopping the Automation

### For Cron Job:

```bash
crontab -e
# Delete the line with run_daily.sh
```

### For Launchd Service:

```bash
launchctl unload com.moonzodiac.daily.plist
```

## Files Created

- `run_daily.sh` - Main execution script
- `setup_cron.sh` - Cron job setup script
- `setup_launchd.sh` - Launchd service setup script
- `com.moonzodiac.daily.plist` - Launchd service configuration
- `logs/` - Directory for log files
- `SCHEDULING.md` - This documentation file
