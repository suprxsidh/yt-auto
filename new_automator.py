import os
import time
import requests
import google.generativeai as genai
# Using an alias for the exceptions module to fix the NameError.
import google.api_core.exceptions as google_exceptions
import asyncio
import edge_tts
import whisper
import re
import json
import random
# Using the standard 'moviepy.editor' import which works with the stable v1.0.3
from moviepy.editor import *


from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.keys import Keys



from datetime import datetime, timedelta


# --- 1. CONFIGURATION ---
# --- Replace with your actual API keys and file paths ---

# IMPORTANT: Update this with the path you found in chrome://version
CHROME_USER_DATA_DIR = "/Users/Suprasidh/coding-projects/youtube-automator/history_channel/chrome-mac-arm64"
# The absolute path to the video file you want to upload
# The script will generate this file, but we define the name here.
VIDEO_FILE_NAME = "final_video.mp4"
VIDEO_FILE_PATH = os.path.abspath(VIDEO_FILE_NAME)

AUDIO_FILENAME = "output_audio.mp3"

MUSIC_FILENAMES = ["bg1.mp3", "bg2.mp3", "bg3.mp3", "bg4.mp3"]

# --- NEW: VOICE LIBRARY ---
# A list of high-quality, natural-sounding voices to be chosen randomly.
VOICES = [
    "en-US-GuyNeural",        # Male (US)
    "en-US-JennyNeural",      # Female (US)
    "en-GB-RyanNeural",       # Male (UK)
    "en-GB-SoniaNeural",      # Female (UK)
    "en-AU-WilliamNeural",    # Male (Australia)
    "en-CA-LiamNeural",       # Male (Canada)
]

# --- NEW: MEMORY CONFIGURATION ---
TOPIC_HISTORY_FILE = "topics_history.txt"

# --- NEW: VIDEO FORMAT CONFIGURATION ---
SHORTS_ASPECT_RATIO = 9/16
SHORTS_SIZE = (1080, 1920)


# --- UPGRADED: SPECIALIZED HISTORY CONTENT STRATEGIES ---
# This agent is now specialized to only produce history-related content.
CONTENT_STRATEGIES = {
    "ancient_civilization_mystery": {
        "theme": "a surprising mystery from an ancient civilization like the Egyptians, Mayans, or Indus Valley",
    },
    "crazy_historical_discoveries": {
        "theme": "the story behind a shocking archaeological or historical discovery that changed what we thought we knew",
    },
    "historical_conspiracies": {
        "theme": "a compelling historical conspiracy theory that makes you question everything",
    },
    "forgotten_rulers": {
        "theme": "the story of a powerful but forgotten king, queen, or emperor from history",
    },
    "bizarre_historical_events": {
        "theme": "a weird historical event that sounds completely made up, but is absolutely true",
    },
    "lost_technologies": {
        "theme": "an ancient technology that was lost to time and baffled scientists for centuries",
    },
    "famous_heists_in_history": {
        "theme": "a brief, engaging story about a daring and famous heist from the past",
    },
    "warrior_cultures_deep_dive": {
        "theme": "a mind-blowing fact about the daily life, training, or beliefs of a famous warrior culture like the Spartans, Vikings, or Samurai",
    }
}

# Upload tracking file
UPLOAD_TRACKER_FILE = "uploaded.txt"

# Define upload schedule times (24-hour format)
UPLOAD_SCHEDULE = {
    0: "17:00",  # First upload at 5:00 PM
    1: "18:30",  # Second upload at 6:30 PM  
    2: "20:00",  # Third upload at 8:00 PM
    3: "21:30",  # Fourth upload at 9:30 PM
    4: "23:00"   # Final upload at 11:00 PM
}

def get_upload_count():
    """Get the current upload count for today"""
    if not os.path.exists(UPLOAD_TRACKER_FILE):
        return 0
    
    try:
        with open(UPLOAD_TRACKER_FILE, 'r') as f:
            content = f.read().strip()
            return int(content) if content else 0
    except (ValueError, FileNotFoundError):
        return 0

def update_upload_count():
    """Increment the upload count"""
    current_count = get_upload_count()
    new_count = current_count + 1
    
    with open(UPLOAD_TRACKER_FILE, 'w') as f:
        f.write(str(new_count))
    
    return new_count

def cleanup_daily_files():
    """Clean up all files created today"""
    print("🧹 Cleaning up all daily files...")
    
    # Remove the tracker file
    if os.path.exists(UPLOAD_TRACKER_FILE):
        os.remove(UPLOAD_TRACKER_FILE)
        print(f"   ✅ Removed {UPLOAD_TRACKER_FILE}")
    
    # Clean up video files created today
    today_date = datetime.now().strftime("%Y%m%d")
    current_dir = os.getcwd()
    
    for filename in os.listdir(current_dir):
        # Remove video files created today
        if filename.startswith(f"history_video_{today_date}") and filename.endswith(".mp4"):
            try:
                os.remove(filename)
                print(f"   ✅ Removed video file: {filename}")
            except Exception as e:
                print(f"   ⚠️ Could not remove {filename}: {e}")
    
    print("🎉 Daily cleanup complete!")

def get_schedule_time():
    """Get the scheduled time for the current upload"""
    upload_count = get_upload_count()
    
    if upload_count >= len(UPLOAD_SCHEDULE):
        print("⚠️ Maximum daily uploads reached!")
        return None
    
    scheduled_time = UPLOAD_SCHEDULE[upload_count]
    print(f"📅 Upload #{upload_count + 1} scheduled for: {scheduled_time}")
    return scheduled_time



# --- NEW: Helper function to force 9:16 aspect ratio ---
def crop_to_aspect_ratio(clip, aspect_ratio=SHORTS_ASPECT_RATIO):
    """
    Crops a video clip to a specified aspect ratio.
    """
    w, h = clip.size
    current_aspect_ratio = w / h

    if current_aspect_ratio > aspect_ratio:
        new_width = int(h * aspect_ratio)
        x_center = w / 2
        x1 = x_center - new_width / 2
        return vfx.crop(clip, x1=x1, width=new_width)
    else:
        new_height = int(w / aspect_ratio)
        y_center = h / 2
        y1 = y_center - new_height / 2
        return vfx.crop(clip, y1=y1, height=new_height)

# --- 6. UPGRADED: CREATE THE FINAL VIDEO WITH MORE POLISH ---
d
        
        # Try to find and click the visibility dropdown
        schedule_success = False
        print("🔍 Looking for visibility dropdown...")
        
        # Strategy 1: Look for dropdown by various selectors
        dropdown_selectors = [
            "//ytcp-dropdown[@id='privacy-radios']",
            "//ytcp-dropdown[contains(@class, 'privacy')]",
            "//tp-yt-paper-dropdown-menu[contains(@class, 'visibility')]",
            "//ytcp-dropdown//tp-yt-paper-dropdown-menu",
            "//*[@id='privacy-radios']",
            "//ytcp-dropdown",
            "//tp-yt-paper-dropdown-menu",
            "//*[contains(@class, 'dropdown')][contains(.//text(), 'Public') or contains(.//text(), 'Private')]"
        ]
        
     


# --- MAIN ASYNC WORKFLOW ---
async def main():
    """Main workflow with upload scheduling"""
    
    # Check if we've reached the daily upload limit
    current_uploads = get_upload_count()
    if current_uploads >= len(UPLOAD_SCHEDULE):
        print("🛑 Daily upload limit reached! No more uploads today.")
        print(f"   Current uploads: {current_uploads}/{len(UPLOAD_SCHEDULE)}")
        return
    
    print(f"📊 Current upload count: {current_uploads}/{len(UPLOAD_SCHEDULE)}")
    
    # --- DYNAMIC FILENAME GENERATION ---
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    video_file_name = f"history_video_{timestamp}.mp4"

    strategy_key = random.choice(list(CONTENT_STRATEGIES.keys()))
    selected_strategy = CONTENT_STRATEGIES[strategy_key]
    print(f"🔥 Selected Content Strategy: {strategy_key}")

    content_package = generate_content_package(selected_strategy)
    if not content_package: return

    script_text = content_package["script"]
    video_query = content_package["video_query"]
    video_title = content_package["title"]
    video_description = content_package["description"]
    
    selected_voice = random.choice(VOICES)
    
    audio_file = await convert_text_to_speech_edge(script_text, selected_voice)
    if not audio_file: return
    
    word_segments = get_word_timestamps(audio_file)
    if not word_segments: return

    video_files = download_multiple_videos(video_query)
    if not video_files: return

    selected_music_file = random.choice(MUSIC_FILENAMES)
    print(f"🎵 Selected background music: {selected_music_file}")
    if not os.path.exists(selected_music_file):
        print(f"❌ Error: Background music file not found! Please ensure '{selected_music_file}' is in the project folder.")
        return

    final_video_file = create_final_video_pro(video_files, audio_file, selected_music_file, word_segments, output_filename=video_file_name)
    if not final_video_file: return

    update_topic_history(content_package["topic"])

    print("\n" + "="*50)
    print("✅ Video generation complete! Proceeding with scheduled upload.")
    print(f"   File created: {final_video_file}")
    print("="*50)

    # --- AUTOMATIC YOUTUBE UPLOAD WITH SCHEDULING ---
    print("\n🚀 Attempting scheduled YouTube upload...")
    upload_success = upload_with_selenium(
        video_path=os.path.abspath(final_video_file),
        title=video_title,
        description=video_description,
        tags=content_package.get("tags", [])
    )

    if upload_success:
        print("🎉 Video successfully scheduled on YouTube!")
        # Show next upload time if not the last upload
        next_count = get_upload_count()
        if next_count < len(UPLOAD_SCHEDULE):
            next_time = UPLOAD_SCHEDULE[next_count]
            print(f"📅 Next upload will be scheduled for: {next_time}")
    else:
        print("❌ Upload failed. Video file saved locally for manual upload.")
        print(f"   File: {final_video_file}")
        print(f"   Title: {video_title}")
        print(f"   Description: {video_description}")

    print("\n🧹 Cleaning up temporary files...")
    # Clean up all downloaded stock videos, but keep the final video until end of day
    files_to_delete = [audio_file] + video_files
    for f in files_to_delete:
        if f and os.path.exists(f): os.remove(f)

    print("✨ Workflow complete! ✨")

if __name__ == "__main__":
    asyncio.run(main())