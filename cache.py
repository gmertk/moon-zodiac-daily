import os
import json
import hashlib
from datetime import datetime, date
from pathlib import Path
import glob

CACHE_DIR = Path("cache")
CACHE_FILE = CACHE_DIR / "daily_cache.json"


def ensure_cache_dir():
    """Ensure cache directory exists"""
    CACHE_DIR.mkdir(exist_ok=True)


def get_cache_key(data_type, **kwargs):
    """Generate a cache key based on data type and parameters"""
    # For daily data, use today's date as part of the key
    today = date.today().isoformat()

    # Create a hash of the parameters
    param_str = json.dumps(kwargs, sort_keys=True)
    param_hash = hashlib.md5(param_str.encode()).hexdigest()[:8]

    return f"{data_type}_{today}_{param_hash}"


def get_cached_data(data_type, **kwargs):
    """Get cached data if it exists and is from today"""
    ensure_cache_dir()

    if not CACHE_FILE.exists():
        return None

    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            cache_data = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return None

    cache_key = get_cache_key(data_type, **kwargs)
    today = date.today().isoformat()

    # Check if we have cached data from today
    if cache_key in cache_data:
        cached_item = cache_data[cache_key]
        if cached_item.get('date') == today:
            # For file-based cache, check if the file exists and has expected size
            data = cached_item.get('data', {})
            if isinstance(data, dict) and 'file_path' in data:
                file_path = data['file_path']
                expected_size = data.get('file_size', 0)

                if os.path.exists(file_path):
                    actual_size = os.path.getsize(file_path)
                    if actual_size == expected_size:
                        print(f"Using cached {data_type} data from today")
                        return cached_item.get('data')
                    else:
                        print(
                            f"Cached {data_type} file size mismatch, regenerating...")
                        return None
                else:
                    print(
                        f"Cached {data_type} file not found, regenerating...")
                    return None
            else:
                print(f"Using cached {data_type} data from today")
                return cached_item.get('data')

    return None


def save_cached_data(data_type, data, **kwargs):
    """Save data to cache with today's date"""
    ensure_cache_dir()

    # Load existing cache
    cache_data = {}
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
        except json.JSONDecodeError:
            cache_data = {}

    # Save new data
    cache_key = get_cache_key(data_type, **kwargs)
    today = date.today().isoformat()

    cache_data[cache_key] = {
        'date': today,
        'data': data,
        'timestamp': datetime.now().isoformat()
    }

    # Save to file
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache_data, f, indent=2, ensure_ascii=False)

    print(f"Cached {data_type} data for today")


def clear_old_cache():
    """Clear cache entries older than 7 days"""
    ensure_cache_dir()

    if not CACHE_FILE.exists():
        return

    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            cache_data = json.load(f)
    except json.JSONDecodeError:
        return

    today = date.today()
    keys_to_remove = []

    for key, item in cache_data.items():
        try:
            cache_date = datetime.fromisoformat(item['date']).date()
            if (today - cache_date).days > 7:
                keys_to_remove.append(key)
        except (ValueError, KeyError):
            keys_to_remove.append(key)

    # Remove old entries
    for key in keys_to_remove:
        del cache_data[key]

    # Save updated cache
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache_data, f, indent=2, ensure_ascii=False)

    if keys_to_remove:
        print(f"Cleared {len(keys_to_remove)} old cache entries")


def clear_cache_files():
    """Clear all cached files from assets directory"""
    assets_dir = "assets"
    removed_count = 0

    if os.path.exists(assets_dir):
        # Find all asset files in daily folders
        for root, dirs, files in os.walk(assets_dir):
            for file_name in files:
                if file_name in ["background.png", "horoscope.mp3", "horoscope_video.mp4"]:
                    file_path = os.path.join(root, file_name)
                    try:
                        os.remove(file_path)
                        removed_count += 1
                        print(f"Removed cached file: {file_path}")
                    except OSError as e:
                        print(f"Error removing {file_path}: {e}")

    if removed_count > 0:
        print(f"Cleared {removed_count} cached files")
    else:
        print("No cached files to remove")
