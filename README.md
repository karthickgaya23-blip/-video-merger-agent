# Video Merger Agent

A LangGraph-based AI agent that merges multiple short video clips (with audio) into a single output video using MoviePy.

---

## How It Works

The agent runs through 4 steps automatically:

```
scan_files → validate_files → merge_videos → verify_output
```

| Step | What it does |
|---|---|
| scan_files | Finds all video files in the input folder, sorts alphabetically |
| validate_files | Checks each video has valid video + audio streams |
| merge_videos | Concatenates all clips into one output file using MoviePy |
| verify_output | Confirms the output file has correct duration and audio |

---

## Requirements

- Python 3.9 or higher
- No manual ffmpeg install needed — MoviePy bundles it automatically

---

## Setup (First Time Only)

**Step 1 — Create a virtual environment:**
```bash
cd C:\Users\karth\Downloads\VideoedotorPython
python -m venv .venv
```

**Step 2 — Activate the virtual environment:**
```bash
.venv\Scripts\activate
```

**Step 3 — Install dependencies:**
```bash
pip install -r requirements.txt
```

---

## How to Run

```bash
python main.py --input-dir "PATH_TO_YOUR_VIDEOS" --output "OUTPUT_FILE.mp4"
```

### Examples

Save merged video in the current folder:
```bash
python main.py --input-dir "C:/Videos/clips" --output "merged.mp4"
```

Save merged video to a specific location:
```bash
python main.py --input-dir "C:/Videos/clips" --output "C:/Videos/merged.mp4"
```

---

## Video Naming & Order

Videos are merged in **alphabetical order by filename**. Use zero-padded numbers to control order:

```
✅ Correct (zero-padded):        ❌ Wrong (no padding):
  01_intro.mp4                     1_intro.mp4
  02_scene.mp4                     10_scene.mp4   ← sorts before 2
  03_outro.mp4                     2_outro.mp4
  10_credits.mp4
```

---

## Supported Video Formats

`.mp4` `.mov` `.avi` `.mkv` `.webm`

---

## Expected Output

```
[INFO] moviepy 2.2.1
[INFO] Input directory : C:\Videos\clips
[INFO] Output file     : C:\Videos\merged.mp4
[INFO] Starting LangGraph agent...

[scan_files] Found 3 video file(s)
  - 01_intro.mp4
  - 02_scene.mp4
  - 03_outro.mp4

[validate_files] OK (duration=10.0s, audio=yes): 01_intro.mp4
[validate_files] OK (duration=10.0s, audio=yes): 02_scene.mp4
[validate_files] OK (duration=10.0s, audio=yes): 03_outro.mp4
[validate_files] 3 valid, 0 invalid

[merge_videos] Loading 3 clip(s) with MoviePy...
[merge_videos] Concatenating -> 'C:\Videos\merged.mp4'

[verify_output] Duration: 30.00s, Has audio: True

[SUCCESS] Merged 3 video(s) into 'C:\Videos\merged.mp4' (30.00s total)
```

---

## Project Structure

```
VideoedotorPython/
├── agent/
│   ├── __init__.py         — exposes build_graph
│   ├── state.py            — LangGraph state schema
│   ├── nodes.py            — all graph nodes (scan, validate, merge, verify)
│   ├── graph.py            — graph wiring and conditional edge routing
│   └── ffmpeg_utils.py     — MoviePy availability check
├── main.py                 — CLI entry point
├── requirements.txt        — Python dependencies
└── README.md
```

---

## Troubleshooting

| Error | Fix |
|---|---|
| `moviepy not found` | Run `pip install -r requirements.txt` |
| `Input directory does not exist` | Check the `--input-dir` path is correct |
| `only 1 valid file found` | Need at least 2 video files in the input folder |
| `Invalid output path` | Use forward slashes: `C:/Videos/merged.mp4` |
| `no audio stream` | The agent skips videos without audio — ensure all clips have audio |

---

## Packaging for Another Machine

Copy the entire project folder to the target machine, then repeat the Setup steps above. No ffmpeg install needed — it is bundled with the `moviepy` package.
