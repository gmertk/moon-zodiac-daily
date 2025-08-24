#!/usr/bin/env python3
"""
Script to regenerate video with improved audio settings
"""

import os
from datetime import datetime
from moviepy import AudioFileClip, ImageClip

# Get today's date for folder organization
TODAY = datetime.now().strftime("%Y-%m-%d")
ASSETS_DIR = "assets"
DAILY_DIR = os.path.join(ASSETS_DIR, TODAY)

# File paths within daily folder
BACKGROUND_IMAGE = os.path.join(DAILY_DIR, "background.png")
OUTPUT_AUDIO = os.path.join(DAILY_DIR, "horoscope.mp3")
OUTPUT_VIDEO = os.path.join(DAILY_DIR, "horoscope_video.mp4")


def regenerate_video():
    """Regenerate video with improved audio settings"""

    # Check if required files exist
    if not os.path.exists(BACKGROUND_IMAGE):
        print(f"Background image not found: {BACKGROUND_IMAGE}")
        return

    if not os.path.exists(OUTPUT_AUDIO):
        print(f"Audio file not found: {OUTPUT_AUDIO}")
        return

    print("Regenerating video with improved audio settings...")

    # Load clips
    audio_clip = AudioFileClip(OUTPUT_AUDIO)
    image_clip = ImageClip(BACKGROUND_IMAGE).with_duration(audio_clip.duration)
    final_clip = image_clip.with_audio(audio_clip)

    # Create backup of existing video
    if os.path.exists(OUTPUT_VIDEO):
        backup_path = OUTPUT_VIDEO.replace('.mp4', '_backup.mp4')
        os.rename(OUTPUT_VIDEO, backup_path)
        print(f"Backed up existing video to: {backup_path}")

    # Generate new video with explicit AAC settings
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

    print("Video regenerated:", OUTPUT_VIDEO)

    # Verify the new video
    from test_audio import test_video_file
    test_video_file(OUTPUT_VIDEO)


if __name__ == "__main__":
    regenerate_video()
