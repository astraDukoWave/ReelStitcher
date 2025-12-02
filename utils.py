"""
Utility functions for ReelStitcher application.
"""
import os
import shutil
from pathlib import Path
from typing import Optional
import streamlit as st
from config import TEMP_DIR, SUPPORTED_VIDEO_FORMATS, SUPPORTED_AUDIO_FORMATS


def validate_file_format(file_name: str, file_type: str) -> bool:
    """
    Validate if the uploaded file has a supported format.
    
    Args:
        file_name: Name of the uploaded file
        file_type: Either 'video' or 'audio'
        
    Returns:
        True if format is supported, False otherwise
    """
    file_ext = Path(file_name).suffix.lower()
    
    if file_type == 'video':
        return file_ext in SUPPORTED_VIDEO_FORMATS
    elif file_type == 'audio':
        return file_ext in SUPPORTED_AUDIO_FORMATS
    else:
        return False


def save_uploaded_file(uploaded_file, prefix: str = "temp") -> Optional[Path]:
    """
    Save an uploaded file to the temporary directory.
    
    Args:
        uploaded_file: Streamlit uploaded file object
        prefix: Prefix for the temporary file name
        
    Returns:
        Path to the saved file, or None if save failed
    """
    try:
        file_ext = Path(uploaded_file.name).suffix
        temp_path = TEMP_DIR / f"{prefix}_{uploaded_file.file_id}{file_ext}"
        
        with open(temp_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())
        
        return temp_path
    except Exception as e:
        st.error(f"Failed to save file {uploaded_file.name}: {str(e)}")
        return None


def cleanup_temp_directory():
    """
    Clean up the temporary directory to free up space.
    This is crucial for running in GitHub Codespaces or limited storage environments.
    """
    try:
        if TEMP_DIR.exists():
            # Remove all files in the directory
            for item in TEMP_DIR.iterdir():
                try:
                    if item.is_file():
                        item.unlink()
                    elif item.is_dir():
                        shutil.rmtree(item)
                except Exception as e:
                    print(f"Warning: Could not delete {item}: {str(e)}")
            
            print(f"Cleaned up temporary directory: {TEMP_DIR}")
    except Exception as e:
        print(f"Warning: Could not clean up temp directory: {str(e)}")


def get_output_filename() -> str:
    """
    Generate a unique output filename for the merged video.
    
    Returns:
        Filename string for the output video
    """
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"reelstitcher_output_{timestamp}.mp4"


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to a human-readable string.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted string (e.g., "2m 30s" or "45s")
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"


def ensure_temp_directory():
    """
    Ensure the temporary directory exists and is writable.
    """
    try:
        TEMP_DIR.mkdir(parents=True, exist_ok=True)
        # Test write access
        test_file = TEMP_DIR / ".test"
        test_file.touch()
        test_file.unlink()
    except Exception as e:
        raise RuntimeError(f"Cannot create or write to temp directory {TEMP_DIR}: {str(e)}")

