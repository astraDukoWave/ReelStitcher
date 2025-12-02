"""
ReelStitcher - Main Streamlit Application

A web app that merges 8 pairs of video/audio inputs into a single vertical (9:16) video reel.
"""
import streamlit as st
from pathlib import Path
from typing import List, Tuple, Optional
import traceback

# Import custom modules
from config import NUM_PAIRS, TARGET_WIDTH, TARGET_HEIGHT
from utils import (
    validate_file_format,
    save_uploaded_file,
    cleanup_temp_directory,
    get_output_filename,
    format_duration,
    ensure_temp_directory
)
from video_processor import (
    process_video_audio_pair,
    concatenate_videos,
    get_video_info
)


def initialize_session_state():
    """Initialize session state variables."""
    if 'processing_complete' not in st.session_state:
        st.session_state.processing_complete = False
    if 'output_video_path' not in st.session_state:
        st.session_state.output_video_path = None


def render_header():
    """Render the application header."""
    st.set_page_config(
        page_title="ReelStitcher",
        page_icon="🎬",
        layout="wide"
    )
    
    st.title("🎬 ReelStitcher")
    st.markdown("""
    ### Create TikTok/Instagram Reels from Multiple Video/Audio Pairs
    
    Upload **8 pairs** of videos and audio files. The app will:
    - Convert each video to vertical 9:16 format (center crop for landscape videos)
    - Stretch audio to match video duration (pitch-preserving)
    - Merge all pairs into a single continuous reel
    
    **Target Resolution:** {width}x{height} (9:16)
    """.format(width=TARGET_WIDTH, height=TARGET_HEIGHT))
    
    st.divider()


def render_upload_interface() -> List[Tuple[Optional[object], Optional[object]]]:
    """
    Render the upload interface with 8 rows of video/audio file uploaders.
    
    Returns:
        List of tuples (video_file, audio_file) for each pair
    """
    st.subheader("📤 Upload Video & Audio Pairs")
    st.markdown("*Upload exactly 8 pairs of video and audio files.*")
    
    pairs = []
    
    # Create 8 rows using a for loop (as specified in requirements)
    for i in range(NUM_PAIRS):
        st.markdown(f"**Pair {i + 1}**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            video_file = st.file_uploader(
                f"Video {i + 1}",
                type=['mp4', 'mov', 'avi', 'mkv', 'webm'],
                key=f"video_{i}",
                help="Upload a video file"
            )
        
        with col2:
            audio_file = st.file_uploader(
                f"Audio {i + 1}",
                type=['mp3', 'wav', 'aac', 'm4a', 'ogg'],
                key=f"audio_{i}",
                help="Upload an audio file (will be stretched to match video duration)"
            )
        
        pairs.append((video_file, audio_file))
        
        # Add a divider between pairs (except after the last one)
        if i < NUM_PAIRS - 1:
            st.divider()
    
    return pairs


def validate_uploads(pairs: List[Tuple[Optional[object], Optional[object]]]) -> Tuple[bool, str]:
    """
    Validate that all required files are uploaded and have valid formats.
    
    Args:
        pairs: List of (video_file, audio_file) tuples
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    for i, (video_file, audio_file) in enumerate(pairs):
        if video_file is None:
            return False, f"Please upload a video file for Pair {i + 1}"
        
        if audio_file is None:
            return False, f"Please upload an audio file for Pair {i + 1}"
        
        # Validate video format
        if not validate_file_format(video_file.name, 'video'):
            return False, f"Unsupported video format for Pair {i + 1}: {video_file.name}"
        
        # Validate audio format
        if not validate_file_format(audio_file.name, 'audio'):
            return False, f"Unsupported audio format for Pair {i + 1}: {audio_file.name}"
    
    return True, ""


def process_all_pairs(pairs: List[Tuple[object, object]]) -> Optional[Path]:
    """
    Process all video/audio pairs and concatenate them into a final video.
    
    Args:
        pairs: List of (video_file, audio_file) tuples
        
    Returns:
        Path to the final output video, or None if processing failed
    """
    try:
        # Ensure temp directory is ready
        ensure_temp_directory()
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        processed_videos = []
        total_pairs = len(pairs)
        
        # Process each pair
        for i, (video_file, audio_file) in enumerate(pairs):
            status_text.text(f"Processing Pair {i + 1}/{total_pairs}...")
            
            # Save uploaded files to temp directory
            video_path = save_uploaded_file(video_file, prefix=f"video_{i}")
            audio_path = save_uploaded_file(audio_file, prefix=f"audio_{i}")
            
            if video_path is None or audio_path is None:
                st.error(f"Failed to save files for Pair {i + 1}")
                return None
            
            # Process this pair
            try:
                processed_video_path = process_video_audio_pair(video_path, audio_path, i)
                processed_videos.append(processed_video_path)
            except Exception as e:
                st.error(f"Error processing Pair {i + 1}: {str(e)}")
                st.error(traceback.format_exc())
                return None
            
            # Update progress
            progress = (i + 1) / (total_pairs + 1)  # +1 for concatenation step
            progress_bar.progress(progress)
        
        # Concatenate all processed videos
        status_text.text("Concatenating all videos into final reel...")
        try:
            final_output_path = concatenate_videos(processed_videos)
        except Exception as e:
            st.error(f"Error concatenating videos: {str(e)}")
            st.error(traceback.format_exc())
            return None
        
        # Complete
        progress_bar.progress(1.0)
        status_text.text("✅ Processing complete!")
        
        return final_output_path
        
    except Exception as e:
        st.error(f"Unexpected error during processing: {str(e)}")
        st.error(traceback.format_exc())
        return None


def render_processing_section(pairs: List[Tuple[Optional[object], Optional[object]]]):
    """
    Render the processing section with generate button and results.
    
    Args:
        pairs: List of (video_file, audio_file) tuples
    """
    st.divider()
    st.subheader("🎥 Generate Reel")
    
    # Validate uploads
    is_valid, error_message = validate_uploads(pairs)
    
    if not is_valid:
        st.warning(error_message)
        st.button("🚀 Generate Reel", disabled=True)
        return
    
    # Generate button
    if st.button("🚀 Generate Reel", type="primary", use_container_width=True):
        st.session_state.processing_complete = False
        st.session_state.output_video_path = None
        
        with st.spinner("Processing your reel... This may take several minutes."):
            output_path = process_all_pairs(pairs)
            
            if output_path and output_path.exists():
                st.session_state.processing_complete = True
                st.session_state.output_video_path = output_path
                st.success("🎉 Your reel has been successfully generated!")
            else:
                st.error("❌ Failed to generate reel. Please check the errors above.")
    
    # Display results if processing is complete
    if st.session_state.processing_complete and st.session_state.output_video_path:
        render_results(st.session_state.output_video_path)


def render_results(output_path: Path):
    """
    Render the results section with video preview and download button.
    
    Args:
        output_path: Path to the generated video file
    """
    st.divider()
    st.subheader("📹 Your Reel is Ready!")
    
    # Get video info
    try:
        video_info = get_video_info(output_path)
        duration = format_duration(video_info['duration'])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Resolution", f"{video_info['width']}x{video_info['height']}")
        with col2:
            st.metric("Duration", duration)
        with col3:
            st.metric("FPS", f"{video_info['fps']:.1f}")
    except Exception as e:
        st.warning(f"Could not retrieve video info: {str(e)}")
    
    # Video preview
    st.video(str(output_path))
    
    # Download button
    try:
        with open(output_path, 'rb') as f:
            video_bytes = f.read()
        
        st.download_button(
            label="⬇️ Download Reel",
            data=video_bytes,
            file_name=get_output_filename(),
            mime="video/mp4",
            type="primary",
            use_container_width=True
        )
    except Exception as e:
        st.error(f"Failed to prepare download: {str(e)}")
    
    # Cleanup button
    if st.button("🧹 Clean Up Temporary Files", use_container_width=True):
        cleanup_temp_directory()
        st.session_state.processing_complete = False
        st.session_state.output_video_path = None
        st.success("Temporary files cleaned up!")
        st.rerun()


def render_footer():
    """Render the application footer."""
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p><strong>ReelStitcher</strong> - Built with Streamlit & MoviePy</p>
        <p style='font-size: 0.9em;'>
            💡 <em>Tip: For best results on GitHub Codespaces, use the cleanup button after downloading your reel.</em>
        </p>
    </div>
    """, unsafe_allow_html=True)


def main():
    """Main application entry point."""
    try:
        # Initialize
        initialize_session_state()
        
        # Render UI
        render_header()
        pairs = render_upload_interface()
        render_processing_section(pairs)
        render_footer()
        
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.error(traceback.format_exc())


if __name__ == "__main__":
    main()

