# Moon Zodiac Daily

A Python script that creates daily horoscope videos by:

1. Fetching current moon phase and zodiac information
2. Generating a horoscope in Turkish
3. Creating a magical background image
4. Converting text to speech
5. Combining audio and image into a video

## Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd moon-zodiac-daily
   ```

2. **Create and activate virtual environment**

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API keys**
   - Copy `.env.example` to `.env` (or create `.env` file)
   - Add your API keys:
     ```
     OPENAI_API_KEY=your_openai_api_key_here
     ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
     VOICE_ID=your_turkish_voice_id_here
     ```

## Required API Keys

- **OpenAI API Key**: Get from [OpenAI Platform](https://platform.openai.com/account/api-keys)
- **ElevenLabs API Key**: Get from [ElevenLabs](https://elevenlabs.io/)
- **ElevenLabs Voice ID**: Find your preferred Turkish voice ID from ElevenLabs dashboard

## Usage

Run the script:

```bash
python main.py
```

The script will:

1. Fetch moon and zodiac information
2. Generate a horoscope in Turkish
3. **Interactive background selection**: Choose to create a new background or use a previous one
4. **Interactive audio selection**: Choose to generate new audio or use a previous one
5. Create a video file

## File Organization

Assets are organized by date in the following structure:

```
assets/
  YYYY-MM-DD/
    background.png
    horoscope.mp3
    horoscope_video.mp4
```

## Interactive Features

### Background Selection

When creating a background image, the script will:

- Show you a list of previous background images (last 5)
- Allow you to choose to create a new one or reuse a previous one
- Copy the selected background to today's folder

### Audio Selection

When generating audio, the script will:

- Show you a list of previous audio files (last 5)
- Allow you to choose to generate new audio or reuse a previous one
- Copy the selected audio to today's folder

## Utility Scripts

### List Assets

View all daily assets:

```bash
python list_assets.py
```

View today's assets only:

```bash
python list_assets.py today
```

## Generated Files

Each day's assets are stored in `assets/YYYY-MM-DD/`:

- `background.png` - Generated background image
- `horoscope.mp3` - Audio file
- `horoscope_video.mp4` - Final video

## Notes

- The `.env` file is ignored by git to keep your API keys secure
- Generated files are organized by date in the `assets/` directory
- The script creates vertical videos optimized for TikTok/Instagram
- **Caching**: The script caches API responses daily to avoid redundant API calls and reduce costs
- Cache is automatically cleaned up after 7 days
- **Interactive Choices**: You can reuse previous backgrounds and audio files to save API costs
