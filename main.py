import os
import requests
from moviepy import ImageClip, AudioFileClip
from openai import OpenAI
from dotenv import load_dotenv
import re
import json
from cache import get_cached_data, save_cached_data, clear_old_cache
from datetime import datetime
from pathlib import Path

# Load environment variables
load_dotenv()

# === CONFIG ===
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
VOICE_ID = os.getenv("VOICE_ID")

# Get today's date for folder organization
TODAY = datetime.now().strftime("%Y-%m-%d")
ASSETS_DIR = "assets"
DAILY_DIR = os.path.join(ASSETS_DIR, TODAY)

# Create daily directory if it doesn't exist
os.makedirs(DAILY_DIR, exist_ok=True)

# File paths within daily folder
BACKGROUND_IMAGE = os.path.join(DAILY_DIR, "background.png")
OUTPUT_AUDIO = os.path.join(DAILY_DIR, "horoscope.mp3")
OUTPUT_VIDEO = os.path.join(DAILY_DIR, "horoscope_video.mp4")

client = OpenAI(api_key=OPENAI_API_KEY)

# === STEP 1: SEARCH MOON INFO & CREATE HOROSCOPE TEXT ===


def get_moon_info_and_horoscope():
    # Check cache first
    cached_result = get_cached_data("horoscope", date=TODAY)
    if cached_result:
        return cached_result
    print(f"Searching for moon info and horoscope for {TODAY}...")
    search_prompt = f"""
    Check https://tr.astro-seek.com/ay-fazlari-takvimi-ayin-evreleri-takvimi-buguen for the moon phase. Then search the web for today's ({TODAY}) moon phase and which zodiac sign the moon is in. 
    Give me the result in JSON with two fields: 
    {{"phase": "...", "zodiac": "..."}}.
    Then write a 1-paragraph horoscope in Turkish starting with:
    "Bugün ay {{zodiac}} burcunda."
    There should be no links or urls in the horoscope paragraph. Because we will use it in a video.
    Then in the end of the horoscope paragraph, add a viral hook for the user to comment on the video.
    """
    resp = client.responses.create(
        model="gpt-4o-mini",
        input=search_prompt,
        tools=[{"type": "web_search"}]
    )
    result = resp.output_text.strip()

    # Cache the result
    save_cached_data("horoscope", result, date=TODAY)

    return result

# === STEP 2: CREATE BACKGROUND IMAGE ===


def list_available_backgrounds():
    """List all available background images from previous days"""
    assets_dir = Path("assets")
    available_images = []

    if not assets_dir.exists():
        return available_images

    for daily_folder in assets_dir.iterdir():
        if daily_folder.is_dir():
            background_path = daily_folder / "background.png"
            if background_path.exists():
                available_images.append({
                    'date': daily_folder.name,
                    'path': str(background_path)
                })

    return sorted(available_images, key=lambda x: x['date'], reverse=True)


def create_magical_background(phase, zodiac):
    # Check if today's background already exists
    if os.path.exists(BACKGROUND_IMAGE):
        print(f"Background image already exists for today: {BACKGROUND_IMAGE}")
        return
        print("Invalid choice. Please enter 0-5.")

    print("Creating new magical background...")
    prompt = f"""Guzel bir resim olustur. Insanlarin dikkatini ceken, 
    {zodiac} burcuna uygun. Resimde hicbir metin olmamasi gerekiyor."""

    result = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1792"
    )

    image_url = result.data[0].url
    img_data = requests.get(image_url).content
    with open(BACKGROUND_IMAGE, "wb") as f:
        f.write(img_data)

    # Cache the image generation (we cache the prompt and parameters)
    save_cached_data("background_image", {
                     "prompt": prompt, "url": image_url}, phase=phase, zodiac=zodiac, date=TODAY)
    print("Background image saved:", BACKGROUND_IMAGE)

# === STEP 3: GENERATE AUDIO WITH ELEVENLABS ===


def verify_audio_properties(audio_path):
    """Verify audio properties to ensure compatibility"""
    try:
        from pydub import AudioSegment
        audio = AudioSegment.from_mp3(audio_path)
        print(f"Audio properties:")
        print(f"  - Duration: {len(audio) / 1000:.2f} seconds")
        print(f"  - Sample rate: {audio.frame_rate} Hz")
        print(f"  - Channels: {audio.channels}")
        print(f"  - Bit depth: {audio.sample_width * 8} bits")
        print(f"  - File size: {os.path.getsize(audio_path) / 1024:.1f} KB")

        # Check if audio has actual content (not silent)
        if audio.dBFS > -50:  # If audio is louder than -50 dB
            print(f"  - Audio level: {audio.dBFS:.1f} dBFS (has content)")
        else:
            print(
                f"  - Audio level: {audio.dBFS:.1f} dBFS (very quiet/silent)")

    except ImportError:
        print("pydub not available, skipping audio verification")
    except Exception as e:
        print(f"Error verifying audio: {e}")


def list_available_audios():
    """List all available audio files from previous days"""
    assets_dir = Path("assets")
    available_audios = []

    if not assets_dir.exists():
        return available_audios

    for daily_folder in assets_dir.iterdir():
        if daily_folder.is_dir():
            audio_path = daily_folder / "horoscope.mp3"
            if audio_path.exists():
                available_audios.append({
                    'date': daily_folder.name,
                    'path': str(audio_path)
                })

    return sorted(available_audios, key=lambda x: x['date'], reverse=True)


def text_to_speech_elevenlabs(text):
    # Check if today's audio already exists
    if os.path.exists(OUTPUT_AUDIO):
        print(f"Audio file already exists for today: {OUTPUT_AUDIO}")
        return

    print("Generating new audio...")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "text": text,
        "model_id": "eleven_v3",
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.5},
        # Specify output format with sample rate and bitrate
        "output_format": "mp3_44100_128",
        "optimize_streaming_latency": 0
    }
    r = requests.post(url, json=payload, headers=headers)
    if r.status_code == 200:
        with open(OUTPUT_AUDIO, "wb") as f:
            f.write(r.content)

        # Cache the audio generation
        save_cached_data(
            "audio", {"text": text, "voice_id": VOICE_ID}, text=text, date=TODAY)
        print("Audio saved:", OUTPUT_AUDIO)

        # Verify audio properties
        verify_audio_properties(OUTPUT_AUDIO)
    else:
        raise Exception(f"ElevenLabs error: {r.status_code} {r.text}")

# === STEP 4: CREATE VIDEO ===


def create_video():
    audio_clip = AudioFileClip(OUTPUT_AUDIO)
    image_clip = ImageClip(BACKGROUND_IMAGE).with_duration(audio_clip.duration)
    final_clip = image_clip.with_audio(audio_clip)

    # Specify audio codec and parameters for better cross-platform compatibility
    # Use more explicit settings to ensure AAC codec is applied
    final_clip.write_videofile(
        OUTPUT_VIDEO,
        fps=24,
        audio_codec='aac',  # Use AAC codec for better mobile compatibility
        audio_bitrate='128k',  # Set audio bitrate
        codec='libx264',  # Explicitly set video codec
        preset='medium',  # Balance between quality and encoding speed
        ffmpeg_params=[
            '-c:a', 'aac',  # Force AAC audio codec
            '-b:a', '128k',  # Set audio bitrate
            '-ar', '44100',  # Set audio sample rate
            '-ac', '2'  # Set to stereo (better compatibility)
        ]
    )
    print("Video created:", OUTPUT_VIDEO)

    # Verify video properties
    verify_video_properties(OUTPUT_VIDEO)


def verify_video_properties(video_path):
    """Verify video properties to ensure compatibility"""
    try:
        from moviepy import VideoFileClip
        video = VideoFileClip(video_path)
        print(f"Video properties:")
        print(f"  - Duration: {video.duration:.2f} seconds")
        print(f"  - Resolution: {video.size[0]}x{video.size[1]}")
        print(f"  - FPS: {video.fps}")
        print(f"  - Has audio: {video.audio is not None}")
        if video.audio:
            print(f"  - Audio duration: {video.audio.duration:.2f} seconds")
            print(f"  - Audio sample rate: {video.audio.fps} Hz")
        print(
            f"  - File size: {os.path.getsize(video_path) / 1024 / 1024:.1f} MB")
        video.close()

    except Exception as e:
        print(f"Error verifying video: {e}")


# === MAIN ===
if __name__ == "__main__":
    # Validate API keys
    if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here":
        print("Error: Please set your OpenAI API key in the .env file")
        exit(1)
    if not ELEVENLABS_API_KEY or ELEVENLABS_API_KEY == "your_elevenlabs_api_key_here":
        print("Error: Please set your ElevenLabs API key in the .env file")
        exit(1)
    if not VOICE_ID or VOICE_ID == "your_turkish_voice_id_here":
        print("Error: Please set your ElevenLabs Voice ID in the .env file")
        exit(1)

    # Clean up old cache entries
    # clear_old_cache()

    print("Fetching moon info & horoscope...")
    horoscope_text = get_moon_info_and_horoscope()

    # Extract zodiac & phase from text
    # Here we assume the first part contains the JSON object

    match = re.search(r"\{.*?\}", horoscope_text, re.DOTALL)
    moon_data = json.loads(match.group()) if match else {}
    phase = moon_data.get("phase", "unknown phase")
    zodiac = moon_data.get("zodiac", "unknown zodiac")

    # Remove the JSON part to get only the horoscope
    horoscope_paragraph = horoscope_text.replace(
        match.group(), "").strip() if match else horoscope_text

    print(f"Moon Phase: {phase}, Zodiac: {zodiac}")
    print("Horoscope:", horoscope_paragraph)

    print("Creating magical background...")
    create_magical_background(phase, zodiac)

    print("Generating audio...")
    text_to_speech_elevenlabs(horoscope_paragraph)

    print("Creating video...")
    create_video()
