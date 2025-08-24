#!/usr/bin/env python3
"""
Utility script to list and manage daily assets.
"""

import os
from datetime import datetime
from pathlib import Path


def list_daily_assets():
    """List all daily assets organized by date"""
    assets_dir = Path("assets")

    if not assets_dir.exists():
        print("No assets directory found.")
        return

    print("Daily Assets:")
    print("=" * 50)

    # Get all daily folders sorted by date
    daily_folders = sorted(
        [d for d in assets_dir.iterdir() if d.is_dir()], reverse=True)

    if not daily_folders:
        print("No daily folders found.")
        return

    for daily_folder in daily_folders:
        date_str = daily_folder.name
        print(f"\n📅 {date_str}:")

        # List files in this daily folder
        files = list(daily_folder.iterdir())
        if files:
            for file_path in sorted(files):
                if file_path.is_file():
                    size_mb = file_path.stat().st_size / (1024 * 1024)
                    print(f"  📄 {file_path.name} ({size_mb:.1f} MB)")
        else:
            print("  (empty folder)")

    print(f"\nTotal daily folders: {len(daily_folders)}")


def get_today_assets():
    """Show today's assets"""
    today = datetime.now().strftime("%Y-%m-%d")
    today_dir = Path("assets") / today

    print(f"Today's Assets ({today}):")
    print("=" * 30)

    if not today_dir.exists():
        print("No assets for today yet.")
        return

    files = list(today_dir.iterdir())
    if files:
        for file_path in sorted(files):
            if file_path.is_file():
                size_mb = file_path.stat().st_size / (1024 * 1024)
                print(f"📄 {file_path.name} ({size_mb:.1f} MB)")
    else:
        print("(empty folder)")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "today":
        get_today_assets()
    else:
        list_daily_assets()
