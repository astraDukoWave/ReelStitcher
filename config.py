"""
Configuration settings for ReelStitcher application.
"""
import os
from pathlib import Path

# Number of video/audio pairs
NUM_PAIRS = 8

# Target resolution for vertical video (9:16 aspect ratio)
TARGET_WIDTH = 1080
TARGET_HEIGHT = 1920

# Alternative resolutions (can be changed if needed)
# TARGET_WIDTH = 720
# TARGET_HEIGHT = 1280

# Temporary directory for processing
TEMP_DIR = Path("/tmp/reelstitcher")
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Supported file formats
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov', '.avi', '.mkv', '.webm']
SUPPORTED_AUDIO_FORMATS = ['.mp3', '.wav', '.aac', '.m4a', '.ogg']

# FFmpeg settings
FFMPEG_THREADS = 4
VIDEO_CODEC = 'libx264'
AUDIO_CODEC = 'aac'
VIDEO_BITRATE = '5000k'
AUDIO_BITRATE = '192k'

# atempo filter constraints (FFmpeg limitation: 0.5 to 2.0)
ATEMPO_MIN = 0.5
ATEMPO_MAX = 2.0

