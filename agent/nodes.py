from __future__ import annotations

import os

from agent.state import VideoMergerState

SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}


# ---------------------------------------------------------------------------
# Node 1: scan_files
# ---------------------------------------------------------------------------

def scan_files(state: VideoMergerState) -> dict:
    """Scan input_dir for video files and sort them alphabetically by filename."""
    input_dir = state["input_dir"]

    if not os.path.isdir(input_dir):
        return {
            "discovered_files": [],
            "error_message": f"Input directory does not exist: {input_dir}",
        }

    found = []
    for entry in os.scandir(input_dir):
        if entry.is_file():
            ext = os.path.splitext(entry.name)[1].lower()
            if ext in SUPPORTED_EXTENSIONS:
                found.append(os.path.abspath(entry.path))

    # Alphabetical sort by basename, case-insensitive
    found.sort(key=lambda p: os.path.basename(p).lower())

    print(f"[scan_files] Found {len(found)} video file(s) in '{input_dir}'")
    for f in found:
        print(f"  - {os.path.basename(f)}")

    return {"discovered_files": found, "error_message": None}


# ---------------------------------------------------------------------------
# Node 2: validate_files
# ---------------------------------------------------------------------------

def validate_files(state: VideoMergerState) -> dict:
    """Try loading each file with MoviePy to confirm it has video and audio."""
    from moviepy import VideoFileClip

    valid: list[str] = []
    invalid: list[str] = []

    for path in state["discovered_files"]:
        try:
            clip = VideoFileClip(path)
            has_video = clip.duration > 0
            has_audio = clip.audio is not None
            clip.close()

            if has_video and has_audio:
                print(f"[validate_files] OK (duration={clip.duration:.1f}s, audio=yes): {os.path.basename(path)}")
                valid.append(path)
            else:
                reason = []
                if not has_video:
                    reason.append("no video")
                if not has_audio:
                    reason.append("no audio")
                print(f"[validate_files] SKIP ({', '.join(reason)}): {os.path.basename(path)}")
                invalid.append(path)

        except Exception as exc:
            print(f"[validate_files] SKIP (error: {exc}): {os.path.basename(path)}")
            invalid.append(path)

    passed = len(valid) >= 2
    err = None
    if not passed:
        err = (
            f"Validation failed: only {len(valid)} valid video+audio file(s) found "
            f"(need at least 2). Invalid/skipped: {[os.path.basename(p) for p in invalid]}"
        )

    print(f"[validate_files] {len(valid)} valid, {len(invalid)} invalid")

    return {
        "valid_files": valid,
        "invalid_files": invalid,
        "validation_passed": passed,
        "error_message": err,
    }


# ---------------------------------------------------------------------------
# Node 3: merge_videos  (MoviePy)
# ---------------------------------------------------------------------------

def merge_videos(state: VideoMergerState) -> dict:
    """Use MoviePy to concatenate all valid video clips into one output file."""
    from moviepy import VideoFileClip, concatenate_videoclips

    valid_files = state["valid_files"]
    output_path = state["output_path"]

    # Ensure the output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    print(f"[merge_videos] Loading {len(valid_files)} clip(s) with MoviePy...")

    clips = []
    try:
        for path in valid_files:
            clip = VideoFileClip(path)
            clips.append(clip)
            print(f"  - {os.path.basename(path)} ({clip.duration:.1f}s)")

        print(f"[merge_videos] Concatenating -> '{output_path}'")
        final = concatenate_videoclips(clips, method="compose")

        final.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            logger="bar",          # show progress bar
        )

        final.close()
        succeeded = True
        err = None
        print("[merge_videos] Done.")

    except Exception as exc:
        succeeded = False
        err = f"MoviePy merge failed: {exc}"
        print(f"[merge_videos] ERROR: {exc}")
    finally:
        for clip in clips:
            try:
                clip.close()
            except Exception:
                pass

    return {
        "concat_list_path": "",   # not used with MoviePy
        "merge_succeeded": succeeded,
        "error_message": err,
    }


# ---------------------------------------------------------------------------
# Node 4: verify_output
# ---------------------------------------------------------------------------

def verify_output(state: VideoMergerState) -> dict:
    """Use MoviePy to verify the merged output has duration > 0 and audio."""
    from moviepy import VideoFileClip

    output_path = state["output_path"]

    if not os.path.isfile(output_path):
        return {
            "output_duration": 0.0,
            "output_has_audio": False,
            "verify_passed": False,
            "error_message": f"Output file not found after merge: {output_path}",
        }

    try:
        clip = VideoFileClip(output_path)
        duration = clip.duration
        has_audio = clip.audio is not None
        clip.close()

        passed = duration > 0 and has_audio
        print(f"[verify_output] Duration: {duration:.2f}s, Has audio: {has_audio}")

        err = None if passed else (
            f"Output verification failed: duration={duration:.2f}s, has_audio={has_audio}"
        )
    except Exception as exc:
        duration, has_audio, passed = 0.0, False, False
        err = f"MoviePy verification error: {exc}"
        print(f"[verify_output] {err}")

    return {
        "output_duration": duration,
        "output_has_audio": has_audio,
        "verify_passed": passed,
        "error_message": err,
    }


# ---------------------------------------------------------------------------
# Terminal nodes
# ---------------------------------------------------------------------------

def handle_error(state: VideoMergerState) -> dict:
    print(f"\n[ERROR] Agent failed: {state.get('error_message', 'Unknown error')}")
    return {}


def handle_success(state: VideoMergerState) -> dict:
    n = len(state.get("valid_files", []))
    dur = state.get("output_duration", 0.0)
    out = state.get("output_path", "")
    print(f"\n[SUCCESS] Merged {n} video(s) into '{out}' ({dur:.2f}s total)")
    return {}
