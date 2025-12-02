"""
Audio processing module with pitch-preserving time-stretch using FFmpeg atempo filter.
"""
import subprocess
from pathlib import Path
from typing import Optional
import streamlit as st
from moviepy.editor import AudioFileClip
from config import TEMP_DIR, ATEMPO_MIN, ATEMPO_MAX


def get_audio_duration(audio_path: Path) -> float:
    """
    Get the duration of an audio file in seconds.
    
    Args:
        audio_path: Path to the audio file
        
    Returns:
        Duration in seconds
    """
    try:
        audio = AudioFileClip(str(audio_path))
        duration = audio.duration
        audio.close()
        return duration
    except Exception as e:
        raise RuntimeError(f"Failed to get audio duration: {str(e)}")


def stretch_audio_to_duration(audio_path: Path, target_duration: float, output_path: Optional[Path] = None) -> Path:
    """
    Stretch or compress audio to match target duration using FFmpeg's atempo filter.
    This preserves the pitch (no chipmunk effect).
    
    The atempo filter has a constraint: it only accepts values between 0.5 and 2.0.
    For larger changes, we chain multiple atempo filters.
    
    Args:
        audio_path: Path to the input audio file
        target_duration: Target duration in seconds
        output_path: Optional output path (auto-generated if not provided)
        
    Returns:
        Path to the processed audio file
    """
    try:
        # Get current duration
        current_duration = get_audio_duration(audio_path)
        
        # Calculate the speed ratio
        speed_ratio = current_duration / target_duration
        
        # Generate output path if not provided
        if output_path is None:
            output_path = TEMP_DIR / f"stretched_{audio_path.name}"
        
        # Build atempo filter chain
        atempo_filters = build_atempo_filter_chain(speed_ratio)
        
        # Construct FFmpeg command
        cmd = [
            'ffmpeg',
            '-y',  # Overwrite output file if it exists
            '-i', str(audio_path),
            '-filter:a', atempo_filters,
            '-vn',  # No video
            str(output_path)
        ]
        
        # Execute FFmpeg command
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode != 0:
            raise RuntimeError(f"FFmpeg failed: {result.stderr}")
        
        return output_path
        
    except Exception as e:
        raise RuntimeError(f"Failed to stretch audio: {str(e)}")


def build_atempo_filter_chain(speed_ratio: float) -> str:
    """
    Build a chain of atempo filters to achieve the desired speed ratio.
    
    FFmpeg's atempo filter only accepts values between 0.5 and 2.0.
    For ratios outside this range, we chain multiple atempo filters.
    
    Args:
        speed_ratio: The desired speed ratio (e.g., 1.5 means speed up by 1.5x)
        
    Returns:
        FFmpeg filter string (e.g., "atempo=2.0,atempo=1.5")
    """
    if speed_ratio <= 0:
        raise ValueError("Speed ratio must be positive")
    
    filters = []
    remaining_ratio = speed_ratio
    
    # Chain atempo filters to achieve the desired ratio
    while remaining_ratio > ATEMPO_MAX:
        filters.append(f"atempo={ATEMPO_MAX}")
        remaining_ratio /= ATEMPO_MAX
    
    while remaining_ratio < ATEMPO_MIN:
        filters.append(f"atempo={ATEMPO_MIN}")
        remaining_ratio /= ATEMPO_MIN
    
    # Add the final filter for the remaining ratio
    if remaining_ratio != 1.0:
        filters.append(f"atempo={remaining_ratio:.6f}")
    
    return ",".join(filters) if filters else "atempo=1.0"


def process_audio_for_video(audio_path: Path, video_duration: float) -> Path:
    """
    Process audio to match video duration with pitch preservation.
    
    Args:
        audio_path: Path to the audio file
        video_duration: Duration of the video in seconds
        
    Returns:
        Path to the processed audio file
    """
    try:
        audio_duration = get_audio_duration(audio_path)
        
        # If durations are very close (within 0.1 seconds), no processing needed
        if abs(audio_duration - video_duration) < 0.1:
            return audio_path
        
        # Stretch audio to match video duration
        output_path = stretch_audio_to_duration(audio_path, video_duration)
        
        return output_path
        
    except Exception as e:
        st.error(f"Audio processing failed: {str(e)}")
        raise


def extract_audio_from_video(video_path: Path) -> Optional[Path]:
    """
    Extract audio from a video file.
    
    Args:
        video_path: Path to the video file
        
    Returns:
        Path to the extracted audio file, or None if no audio track exists
    """
    try:
        audio = AudioFileClip(str(video_path))
        if audio.duration is None or audio.duration == 0:
            return None
        
        output_path = TEMP_DIR / f"extracted_{video_path.stem}.wav"
        audio.write_audiofile(str(output_path), verbose=False, logger=None)
        audio.close()
        
        return output_path
    except Exception:
        # Video might not have audio track
        return None

