"""
Video Merger Agent — CLI entry point.

Usage:
    python main.py --input-dir "path/to/clips" --output "merged.mp4"

The agent scans the input directory for video files, sorts them
alphabetically by filename, validates each file with MoviePy,
merges them into a single output file, and verifies the result.
"""

import argparse
import os
import sys

from agent.ffmpeg_utils import check_moviepy_available, get_moviepy_version
from agent.graph import build_graph


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="LangGraph agent that merges short video clips into a single output file.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --input-dir "C:/Videos/clips" --output "C:/Videos/merged.mp4"
  python main.py --input-dir ./clips --output ./output/final.mp4

Videos are merged in alphabetical order by filename.
Supported formats: .mp4, .mov, .avi, .mkv, .webm

Requirements:
  pip install -r requirements.txt   (moviepy bundles its own ffmpeg)
        """,
    )
    parser.add_argument(
        "--input-dir",
        required=True,
        metavar="DIR",
        help="Directory containing source video files (merged in alphabetical filename order).",
    )
    parser.add_argument(
        "--output",
        required=True,
        metavar="FILE",
        help="Path for the merged output video file (e.g., merged.mp4).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    input_dir = os.path.abspath(args.input_dir)
    output_path = os.path.abspath(args.output)

    # Validate output path — catch bad drive letters like CC: before doing anything
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.splitdrive(output_path)[0].replace(":", "").replace("\\", "").isalpha():
        print(f"[FATAL] Invalid output path: '{args.output}'\nExample: --output C:\\Videos\\merged.mp4")
        sys.exit(1)
    if output_dir and not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir, exist_ok=True)
        except OSError as e:
            print(f"[FATAL] Cannot create output directory '{output_dir}': {e}")
            sys.exit(1)

    # Preflight: confirm moviepy is installed
    if not check_moviepy_available():
        print(
            "[FATAL] moviepy not found.\n"
            "Run: pip install -r requirements.txt"
        )
        sys.exit(1)

    print(f"[INFO] {get_moviepy_version()}")
    print(f"[INFO] Input directory : {input_dir}")
    print(f"[INFO] Output file     : {output_path}")
    print(f"[INFO] Starting LangGraph agent...\n")

    graph = build_graph()

    initial_state = {
        "input_dir":         input_dir,
        "output_path":       output_path,
        "discovered_files":  [],
        "valid_files":       [],
        "invalid_files":     [],
        "validation_passed": False,
        "concat_list_path":  "",
        "merge_succeeded":   False,
        "output_duration":   0.0,
        "output_has_audio":  False,
        "verify_passed":     False,
        "error_message":     None,
    }

    final_state = graph.invoke(initial_state)

    sys.exit(0 if final_state.get("verify_passed") else 1)


if __name__ == "__main__":
    main()
