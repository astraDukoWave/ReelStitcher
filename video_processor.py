"""
Video processing module with center crop logic for 9:16 vertical format.
"""
from pathlib import Path
from typing import Tuple, Optional
import streamlit as st
from moviepy.editor import VideoFileClip, AudioFileClip, CompositeVideoClip, concatenate_videoclips
from config import TARGET_WIDTH, TARGET_HEIGHT, TEMP_DIR, VIDEO_CODEC, AUDIO_CODEC, VIDEO_BITRATE, AUDIO_BITRATE


def get_video_info(video_path: Path) -> dict:
    """
    Get information about a video file.
    
    Args:
        video_path: Path to the video file
        
    Returns:
        Dictionary with video information (width, height, duration, fps)
    """
    try:
        video = VideoFileClip(str(video_path))
        info = {
            'width': video.w,
            'height': video.h,
            'duration': video.duration,
            'fps': video.fps
        }
        video.close()
        return info
    except Exception as e:
        raise RuntimeError(f"Failed to get video info: {str(e)}")


def calculate_crop_parameters(video_width: int, video_height: int, 
                              target_width: int, target_height: int) -> Tuple[int, int]:
    """
    Calculate crop position for center crop.
    
    Args:
        video_width: Original video width
        video_height: Original video height
        target_width: Target width (9:16 format)
        target_height: Target height (9:16 format)
        
    Returns:
        Tuple of (x_center, y_center) for cropping
    """
    # Calculate target aspect ratio
    target_aspect = target_width / target_height
    video_aspect = video_width / video_height
    
    # Determine crop dimensions
    if video_aspect > target_aspect:
        # Video is wider (landscape) - crop width
        crop_height = video_height
        crop_width = int(crop_height * target_aspect)
    else:
        # Video is taller (portrait or close to target) - crop height
        crop_width = video_width
        crop_height = int(crop_width / target_aspect)
    
    # Calculate center position
    x_center = video_width // 2
    y_center = video_height // 2
    
    return x_center, y_center


def process_video_to_vertical(video_path: Path, output_path: Optional[Path] = None) -> Path:
    """
    Process video to vertical 9:16 format using center crop.
    
    Args:
        video_path: Path to the input video file
        output_path: Optional output path (auto-generated if not provided)
        
    Returns:
        Path to the processed video file
    """
    try:
        # Load video
        video = VideoFileClip(str(video_path))
        
        # Get video dimensions
        video_width = video.w
        video_height = video.h
        
        # Calculate target aspect ratio
        target_aspect = TARGET_WIDTH / TARGET_HEIGHT
        video_aspect = video_width / video_height
        
        # Apply center crop if needed
        if abs(video_aspect - target_aspect) > 0.01:  # If aspect ratios differ
            x_center, y_center = calculate_crop_parameters(
                video_width, video_height, TARGET_WIDTH, TARGET_HEIGHT
            )
            
            # Calculate crop dimensions
            if video_aspect > target_aspect:
                # Landscape video - crop width
                crop_height = video_height
                crop_width = int(crop_height * target_aspect)
            else:
                # Portrait or square - crop height
                crop_width = video_width
                crop_height = int(crop_width / target_aspect)
            
            # Crop video to center
            video = video.crop(
                x_center=x_center,
                y_center=y_center,
                width=crop_width,
                height=crop_height
            )
        
        # Resize to target resolution
        video_resized = video.resize((TARGET_WIDTH, TARGET_HEIGHT))
        
        # Generate output path if not provided
        if output_path is None:
            output_path = TEMP_DIR / f"vertical_{video_path.name}"
        
        # Write the processed video (without audio for now)
        video_resized.write_videofile(
            str(output_path),
            codec=VIDEO_CODEC,
            audio=False,
            bitrate=VIDEO_BITRATE,
            verbose=False,
            logger=None
        )
        
        # Clean up
        video.close()
        video_resized.close()
        
        return output_path
        
    except Exception as e:
        raise RuntimeError(f"Failed to process video: {str(e)}")


def merge_video_with_audio(video_path: Path, audio_path: Path, output_path: Optional[Path] = None) -> Path:
    """
    Merge a video file with an audio file.
    
    Args:
        video_path: Path to the video file
        audio_path: Path to the audio file
        output_path: Optional output path (auto-generated if not provided)
        
    Returns:
        Path to the merged video file
    """
    try:
        # Load video and audio
        video = VideoFileClip(str(video_path))
        audio = AudioFileClip(str(audio_path))
        
        # Set audio to video
        video_with_audio = video.set_audio(audio)
        
        # Generate output path if not provided
        if output_path is None:
            output_path = TEMP_DIR / f"merged_{video_path.name}"
        
        # Write the final video
        video_with_audio.write_videofile(
            str(output_path),
            codec=VIDEO_CODEC,
            audio_codec=AUDIO_CODEC,
            bitrate=VIDEO_BITRATE,
            audio_bitrate=AUDIO_BITRATE,
            verbose=False,
            logger=None
        )
        
        # Clean up
        video.close()
        audio.close()
        video_with_audio.close()
        
        return output_path
        
    except Exception as e:
        raise RuntimeError(f"Failed to merge video with audio: {str(e)}")


def concatenate_videos(video_paths: list[Path], output_path: Optional[Path] = None) -> Path:
    """
    Concatenate multiple video files into a single video.
    
    Args:
        video_paths: List of paths to video files
        output_path: Optional output path (auto-generated if not provided)
        
    Returns:
        Path to the concatenated video file
    """
    try:
        if not video_paths:
            raise ValueError("No video paths provided for concatenation")
        
        # Load all video clips
        clips = [VideoFileClip(str(path)) for path in video_paths]
        
        # Concatenate clips
        final_clip = concatenate_videoclips(clips, method="compose")
        
        # Generate output path if not provided
        if output_path is None:
            output_path = TEMP_DIR / "final_output.mp4"
        
        # Write the final video
        final_clip.write_videofile(
            str(output_path),
            codec=VIDEO_CODEC,
            audio_codec=AUDIO_CODEC,
            bitrate=VIDEO_BITRATE,
            audio_bitrate=AUDIO_BITRATE,
            verbose=False,
            logger=None
        )
        
        # Clean up
        for clip in clips:
            clip.close()
        final_clip.close()
        
        return output_path
        
    except Exception as e:
        raise RuntimeError(f"Failed to concatenate videos: {str(e)}")


def process_video_audio_pair(video_path: Path, audio_path: Path, pair_index: int) -> Path:
    """
    Process a single video/audio pair: crop video to 9:16, fit audio to video duration, and merge.
    
    Args:
        video_path: Path to the video file
        audio_path: Path to the audio file
        pair_index: Index of this pair (for naming)
        
    Returns:
        Path to the processed video file with merged audio
    """
    from audio_processor import process_audio_for_video
    
    try:
        # Step 1: Process video to vertical format
        with st.spinner(f"Processing video {pair_index + 1}..."):
            vertical_video_path = process_video_to_vertical(video_path)
        
        # Get video duration
        video_info = get_video_info(vertical_video_path)
        video_duration = video_info['duration']
        
        # Step 2: Process audio to match video duration
        with st.spinner(f"Processing audio {pair_index + 1}..."):
            processed_audio_path = process_audio_for_video(audio_path, video_duration)
        
        # Step 3: Merge video with audio
        with st.spinner(f"Merging pair {pair_index + 1}..."):
            output_path = TEMP_DIR / f"pair_{pair_index:02d}.mp4"
            final_path = merge_video_with_audio(vertical_video_path, processed_audio_path, output_path)
        
        return final_path
        
    except Exception as e:
        st.error(f"Failed to process pair {pair_index + 1}: {str(e)}")
        raise

