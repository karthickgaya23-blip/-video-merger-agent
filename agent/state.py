from __future__ import annotations
from typing import List, Optional
from typing_extensions import TypedDict


class VideoMergerState(TypedDict):
    # --- Inputs (set once by CLI) ---
    input_dir: str               # Absolute path to directory containing source videos
    output_path: str             # Absolute path for the merged output file

    # --- scan_files output ---
    discovered_files: List[str]  # Alphabetically sorted absolute paths of found video files

    # --- validate_files output ---
    valid_files: List[str]       # Files confirmed to have video+audio streams
    invalid_files: List[str]     # Files that failed validation
    validation_passed: bool      # True if >= 2 valid files exist

    # --- merge_videos output ---
    concat_list_path: str        # Path to the temporary ffmpeg concat demuxer list file
    merge_succeeded: bool        # True if ffmpeg exited with code 0

    # --- verify_output output ---
    output_duration: float       # Duration in seconds of the merged output file
    output_has_audio: bool       # True if merged file contains an audio stream
    verify_passed: bool          # True if output meets minimum quality checks

    # --- Error tracking (any node may write here) ---
    error_message: Optional[str] # Human-readable description of any fatal error
