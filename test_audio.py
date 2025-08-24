#!/usr/bin/env python3
"""
Test script to debug audio issues in video generation
"""

import os
import subprocess
import sys
from pathlib import Path


def test_audio_file(audio_path):
    """Test audio file properties using ffprobe"""
    if not os.path.exists(audio_path):
        print(f"Audio file not found: {audio_path}")
        return

    try:
        # Use ffprobe to get detailed audio information
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            audio_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            import json
            data = json.loads(result.stdout)

            print(f"Audio file analysis for: {audio_path}")
            print(f"File size: {os.path.getsize(audio_path) / 1024:.1f} KB")

            # Check format info
            if 'format' in data:
                format_info = data['format']
                print(f"Format: {format_info.get('format_name', 'unknown')}")
                print(
                    f"Duration: {format_info.get('duration', 'unknown')} seconds")
                print(
                    f"Bit rate: {format_info.get('bit_rate', 'unknown')} bps")

            # Check audio stream info
            audio_streams = [s for s in data.get(
                'streams', []) if s.get('codec_type') == 'audio']
            if audio_streams:
                audio = audio_streams[0]
                print(f"Audio codec: {audio.get('codec_name', 'unknown')}")
                print(f"Sample rate: {audio.get('sample_rate', 'unknown')} Hz")
                print(f"Channels: {audio.get('channels', 'unknown')}")
                print(f"Audio bitrate: {audio.get('bit_rate', 'unknown')} bps")
            else:
                print("No audio stream found!")

        else:
            print(f"Error running ffprobe: {result.stderr}")

    except FileNotFoundError:
        print("ffprobe not found. Install ffmpeg to use this feature.")
    except Exception as e:
        print(f"Error analyzing audio: {e}")


def test_video_file(video_path):
    """Test video file properties using ffprobe"""
    if not os.path.exists(video_path):
        print(f"Video file not found: {video_path}")
        return

    try:
        # Use ffprobe to get detailed video information
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            video_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            import json
            data = json.loads(result.stdout)

            print(f"\nVideo file analysis for: {video_path}")
            print(
                f"File size: {os.path.getsize(video_path) / 1024 / 1024:.1f} MB")

            # Check format info
            if 'format' in data:
                format_info = data['format']
                print(f"Format: {format_info.get('format_name', 'unknown')}")
                print(
                    f"Duration: {format_info.get('duration', 'unknown')} seconds")
                print(
                    f"Bit rate: {format_info.get('bit_rate', 'unknown')} bps")

            # Check video stream info
            video_streams = [s for s in data.get(
                'streams', []) if s.get('codec_type') == 'video']
            if video_streams:
                video = video_streams[0]
                print(f"Video codec: {video.get('codec_name', 'unknown')}")
                print(
                    f"Resolution: {video.get('width', 'unknown')}x{video.get('height', 'unknown')}")
                print(f"FPS: {video.get('r_frame_rate', 'unknown')}")

            # Check audio stream info
            audio_streams = [s for s in data.get(
                'streams', []) if s.get('codec_type') == 'audio']
            if audio_streams:
                audio = audio_streams[0]
                print(f"Audio codec: {audio.get('codec_name', 'unknown')}")
                print(f"Sample rate: {audio.get('sample_rate', 'unknown')} Hz")
                print(f"Channels: {audio.get('channels', 'unknown')}")
                print(f"Audio bitrate: {audio.get('bit_rate', 'unknown')} bps")
            else:
                print("No audio stream found in video!")

        else:
            print(f"Error running ffprobe: {result.stderr}")

    except FileNotFoundError:
        print("ffprobe not found. Install ffmpeg to use this feature.")
    except Exception as e:
        print(f"Error analyzing video: {e}")


def main():
    """Main test function"""
    # Find the most recent assets folder
    assets_dir = Path("assets")
    if not assets_dir.exists():
        print("No assets directory found. Run main.py first to generate content.")
        return

    # Get the most recent daily folder
    daily_folders = [d for d in assets_dir.iterdir() if d.is_dir()]
    if not daily_folders:
        print("No daily folders found in assets directory.")
        return

    latest_folder = max(daily_folders, key=lambda x: x.name)
    print(f"Testing files in: {latest_folder}")

    # Test audio file
    audio_path = latest_folder / "horoscope.mp3"
    if audio_path.exists():
        print("\n" + "="*50)
        test_audio_file(str(audio_path))
    else:
        print(f"Audio file not found: {audio_path}")

    # Test video file
    video_path = latest_folder / "horoscope_video.mp4"
    if video_path.exists():
        print("\n" + "="*50)
        test_video_file(str(video_path))
    else:
        print(f"Video file not found: {video_path}")

    print("\n" + "="*50)
    print("Troubleshooting tips:")
    print("1. If audio is missing from video, check if the audio file exists and has content")
    print("2. Ensure ffmpeg is installed for proper video encoding")
    print("3. Try playing the audio file separately to verify it has sound")
    print("4. Check if the video file size is reasonable (should be several MB)")
    print("5. For TikTok compatibility, ensure audio codec is AAC and bitrate is 128k+")


if __name__ == "__main__":
    main()
