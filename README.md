# 🎬 ReelStitcher

A Streamlit web application that merges 8 pairs of video/audio inputs into a single vertical (9:16) video reel optimized for TikTok and Instagram.

## Features

- **8 Video/Audio Pairs**: Upload exactly 8 pairs of video and audio files
- **Vertical Format (9:16)**: Automatically converts videos to 1080x1920 resolution
- **Smart Center Crop**: Landscape videos are center-cropped (no black bars)
- **Pitch-Preserving Audio Stretch**: Uses FFmpeg's `atempo` filter to match audio duration to video without the "chipmunk effect"
- **Clean Concatenation**: Merges all pairs into a single seamless reel
- **Resource Management**: Built-in cleanup for temporary files (ideal for GitHub Codespaces)

## Installation

### Prerequisites

- Python 3.8 or higher
- FFmpeg installed on your system

#### Installing FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use:
```bash
choco install ffmpeg
```

### Setup

1. Clone or navigate to the ReelStitcher directory:
```bash
cd ReelStitcher
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Streamlit app:
```bash
streamlit run app.py
```

2. Open your browser to the URL shown (typically `http://localhost:8501`)

3. Upload 8 pairs of videos and audio files:
   - Each pair consists of one video file and one audio file
   - The audio will be automatically time-stretched to match the video duration
   - Videos will be converted to vertical 9:16 format

4. Click "🚀 Generate Reel"

5. Wait for processing (this may take several minutes)

6. Preview and download your final reel!

7. (Optional) Click "🧹 Clean Up Temporary Files" to free up space

## Technical Details

### Audio Processing
- Uses FFmpeg's `atempo` filter for pitch-preserving time-stretch
- Chains multiple `atempo` filters for large speed changes (FFmpeg limits each to 0.5-2.0x)
- Preserves original pitch to avoid the "chipmunk effect"

### Video Processing
- Target resolution: 1080x1920 (9:16 aspect ratio)
- Center crop for landscape videos
- No black bars added
- Maintains video quality with 5000k bitrate

### File Structure
```
ReelStitcher/
├── app.py                  # Main Streamlit UI
├── config.py               # Configuration settings
├── utils.py                # Validation and cleanup utilities
├── audio_processor.py      # Pitch-preserving audio stretch
├── video_processor.py      # Video cropping and merging
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Supported Formats

### Video
- MP4 (.mp4)
- MOV (.mov)
- AVI (.avi)
- MKV (.mkv)
- WebM (.webm)

### Audio
- MP3 (.mp3)
- WAV (.wav)
- AAC (.aac)
- M4A (.m4a)
- OGG (.ogg)

## Troubleshooting

### "FFmpeg not found" error
Make sure FFmpeg is installed and available in your system PATH:
```bash
ffmpeg -version
```

### Memory issues on GitHub Codespaces
Use the cleanup button after downloading your reel to free up temporary storage.

### Video/audio sync issues
The app uses pitch-preserving time-stretch, which may produce artifacts with extreme speed changes (>2x or <0.5x). For best results, use audio files with durations reasonably close to your video durations.

## License

This project is provided as-is for educational and personal use.

## Credits

Built with:
- [Streamlit](https://streamlit.io/) - Web UI framework
- [MoviePy](https://zulko.github.io/moviepy/) - Video editing library
- [FFmpeg](https://ffmpeg.org/) - Audio/video processing

