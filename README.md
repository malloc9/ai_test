# SmartCharge Price-Optimized Charging Video Project

## Overview

This project creates a production-ready infographic video (30-35 seconds) explaining SmartCharge's Price-Optimized Charging feature using Cinetic Studio v3. The video demonstrates how EV owners can reduce charging costs by automatically selecting the cheapest electricity-price periods.

## Project Structure

```
/workspace/
├── README.md                 # This file - setup and rendering instructions
├── requirements.txt         # Python dependencies (Pillow) for the offline renderer
├── project/
│   ├── data.json             # Centralized storyboard/content/data configuration
│   ├── storyboard.py         # Timed storyboard with all on-screen text and narrative
│   ├── render_video.py       # Offline renderer (Pillow frames + FFmpeg encoding)
│   ├── cinetic-config.cinematic  # Cinetic Studio v3 project configuration
│   ├── audio-credits.txt     # Music and sound-effect attribution/credits
│   ├── assets/               # Project assets (icons, illustrations, exported assets)
│   │   └── music/            # Background music track (to be licensed and placed here)
│   └── src/
│       └── components/         # Reusable components: electricity price chart, 24-hour timeline,
│                               # charging schedule visualization, price comparison, branding
├── renders/
│   ├── preview.mp4           # Preview render of the final video
│   ├── contact-sheet.png     # Visual overview of the final video (contact sheet)
│   └── final.mp4             # Complete rendered video (H.264, 1920×1080, 60 FPS)
├── credits/
│   └── ASSETS.md             # Third-party assets and license information
└── reports/
    └── quality-check.md      # Rendering and review results
```

## Installation and Setup

### Prerequisites

1. **Node.js** v20+ (v24.22.1 available in this environment)
2. **Cinetic Studio v3** skill installed
3. **FFmpeg** and **ffprobe** for video rendering and verification
4. **Python** 3.x for storyboard script execution

### Install Cinetic Studio v3 Skill

```bash
# From the workspace directory
npx skills add Leonxlnx/cinetic --skill cinetic-studio
```

If the skill is not available via npm, install manually:

```bash
# Create the skill directory
mkdir -p ~/.agents/skills/cinetic-studio

# Or download from the Cinetic Studio repository and place in the skills directory
# The skill should contain a SKILL.md file with cinetic-studio instructions
```

### Install FFmpeg

```bash
# On macOS
brew install ffmpeg

# On Ubuntu/Debian
sudo apt-get update && sudo apt-get install -y ffmpeg

# On other systems, consult https://ffmpeg.org/download.html
```

### Install Dependencies

```bash
# From the workspace directory
npm install
# Or install project-specific dependencies
```

### Verify Rendering Environment

```bash
# Check ffmpeg/ffprobe availability
ffmpeg -version
ffprobe -version

# Check Cinetic Studio skill is loaded
pi skill list | grep cinetic-studio

# Verify project directory structure
ls -la project/
ls -la renders/
ls -la credits/
ls -la reports/
```

## Project Configuration

### Centralized Data

All displayed text and numerical data is stored in `/workspace/project/data.json` for easy updates and reference by Cinetic Studio components. The data includes:

- **12 hourly price periods** with price indices (19:00-07:00 window)
- **6 cheapest hourly periods** to highlight (21:00-22:00, 22:00-23:00, 23:00-00:00, 00:00-01:00, 01:00-02:00, 03:00-04:00)
- **Strategy comparison data** (immediate vs. price-optimized)
- **On-screen text** for all 6 scenes
- **Visual identity** (colors, typography, style)
- **Acceptance criteria** for quality verification
- **Audio specifications** and credits

### Key Numerical Values (from the issue)

| Parameter | Value |
|-----------|-------|
| Plug-in time | 19:00 |
| Departure time | 07:00 |
| Available window | 12 hours |
| Required charging duration | 6 hours |
| Immediate charging average price index | 67.5 |
| Optimized charging average price index | 54.17 |
| Average price reduction | 19.7% |

### Price Data (12 hourly periods)

| Hour | Price Index | Expensive |
|------|-------------|-----------|
| 19:00-20:00 | 72 | Yes |
| 20:00-21:00 | 68 | Yes |
| 21:00-22:00 | 45 | No |
| 22:00-23:00 | 42 | No |
| 23:00-00:00 | 40 | No |
| 00:00-01:00 | 38 | No |
| 01:00-02:00 | 35 | No |
| 02:00-03:00 | 50 | Yes |
| 03:00-04:00 | 33 | No |
| 04:00-05:00 | 60 | Yes |
| 05:00-06:00 | 65 | Yes |
| 06:00-07:00 | 70 | Yes |

**6 Cheapest Hours:** 21:00-22:00, 22:00-23:00, 23:00-00:00, 00:00-01:00, 01:00-02:00, 03:00-04:00

## Scenes (0–35 seconds)

| Scene | Time | Topic |
|-------|------|-------|
| 1 | 0–5s | Electricity prices change throughout the day |
| 2 | 5–10s | SmartCharge automatically finds cheapest periods |
| 3 | 10–16s | User defines charging requirements (19:00–07:00, 6 hours needed) |
| 4 | 16–26s | Optimization process and selected periods |
| 5 | 26–31s | Strategy comparison: immediate vs. price-optimized |
| 6 | 31–35s | Closing with SmartCharge branding |

## Acceptance Criteria

All of the following must pass:

- [ ] Video duration between 30 and 35 seconds
- [ ] 1920 × 1080 at 60 FPS
- [ ] H.264 MP4 encoding
- [ ] SmartCharge branding and color palette consistent throughout (primary: dark green, teal, light blue; accent: green for optimized, orange for expensive)
- [ ] 12-hour charging window correctly represented (19:00–07:00)
- [ ] All 12 sample price values displayed correctly
- [ ] Exactly six cheapest hourly periods selected
- [ ] Selected periods match specified schedule (21:00–22:00, 22:00–23:00, 23:00–00:00, 00:00–01:00, 01:00–02:00, 03:00–04:00)
- [ ] Comparison correctly shows 67.5 versus 54.17 average price index
- [ ] Displayed saving is approximately 19.7%
- [ ] Illustrative-data disclaimer visible
- [ ] All text readable and correctly timed
- [ ] Audio properly licensed and balanced
- [ ] Final video and editable project delivered
- [ ] Complete video reviewed after rendering

## Scenes Description

### Scene 1: The Problem (0–5 seconds)
- Electricity prices change throughout the day
- Why charge when electricity is expensive?
- Visual: EV connected to charging station, animated electricity-price chart appearing

### Scene 2: Introduce SmartCharge (5–10 seconds)
- Let SmartCharge find the best time to charge
- Price-Optimized Charging
- Visual: Transition from price chart to SmartCharge interface, charging schedule being generated

### Scene 3: Define Charging Requirements (10–16 seconds)
- 12 hours available (19:00–07:00)
- 6 cheapest hours selected
- Charging automatically follows the best prices
- Horizontal 24-hour timeline with vehicle plugged in at 19:00 and departure at 07:00
- 12 hourly price bars, optimization process scanning timeline
- 6 cheapest hours highlighted, selected periods connected to charging schedule below

### Scene 4: Optimization Comparison (16–26 seconds)
- Summary of optimization results
- Price data displayed
- Transition to strategy comparison

### Scene 5: Strategy Comparison (26–31 seconds)
- Same charging time, lower electricity cost
- 19.7% lower average price
- Two side-by-side charging strategies:
  - Strategy A: Immediate Charging (19:00, 6 consecutive hours, avg price 67.5)
  - Strategy B: Price-Optimized Charging (21:00, 6 cheapest hours, avg price 54.17)
- Disclaimer: "Illustrative example based on normalized price indices. Actual savings depend on market prices, tariffs and charging conditions."

### Scene 6: Closing (31–35 seconds)
- Your car is ready when you are
- SmartCharge — Smarter charging. Lower costs.
- SmartCharge logo and website: https://smartcharge.it.com/en/smart-charging/
- EV with full battery, ready to depart

## Audio

### Background Music
- **Track:** "Modern Pulse" (licensed royalty-free track)
- **Composer/Source:** Epidemic Sound / Artlist.io (to be confirmed)
- **License:** Commercial license for video production
- **Description:** Subtle, modern electronic background music with steady BPM (~120) that builds gently through the video. No vocals.
- **Usage:** Plays throughout the entire video, ducking under sound effects and dialogue

### Sound Effects
1. Chart Appearance - "chiptune-light-01" (Scene 1, 0.5s)
2. Bar Animation - "bar-rise-02" (Scene 3, staggered)
3. Optimization Scan - "scan-complete-03" (Scene 3, 11.0s)
4. Period Selection - "check-mark-01" (Scene 3, 12.5s)
5. Schedule Transition - "transition-04" (Scene 5, 26.0s)
6. Price Comparison - "percentage-02" (Scene 5, 28.5s)
7. Disclaimer Appear - "text-appear-01" (Scene 5, 29.5s)
8. Logo Fade - "logo-fade-01" (Scene 6, 31.0s)
9. Full Battery Icon - "battery-full-01" (Scene 6, 32.0s)
10. Text Fade-Out - "text-fade-01" (Scene 6, 34.5s)

### Audio Levels
- Music at -23 LUFS integrated loudness
- Sound effects balanced under music
- Final mix consistent throughout

## Charging planner

The repository also contains a standalone, standard-library-only Python
command-line tool, `charge_planner`, that turns hourly electricity prices
into the cheapest EV charging schedule. It does not touch the video
project.

Usage:

```bash
python3 -m charge_planner --prices examples/prices.csv --need-kwh 40 --max-kw 11 --start 2026-01-05T18:00 --deadline 2026-01-06T06:00
```

Arguments:

| Argument | Meaning |
|---|---|
| `--prices FILE` | CSV with header `start,price`; one row per hour (`start` is an ISO local date-time, `price` is the price per kWh). Extra columns are ignored. |
| `--need-kwh N` | Energy to add, in kWh (> 0). |
| `--max-kw P` | Charger power, in kW (> 0). One hour of charging adds at most `P` kWh. |
| `--start DATETIME` | The car is plugged in at this time (ISO local date-time). |
| `--deadline DATETIME` | The car must be charged by this time (ISO local date-time). |

Rules: a slot is usable only if it starts at or after `--start` and ends
(start + 1 hour) at or before `--deadline`. Usable slots are used
cheapest first; on equal prices the earlier slot comes first. Each chosen
slot gets `min(max_kw, still needed)` kWh, so only the last chosen slot
can be partial. The result is one JSON object on stdout:

```json
{"schedule": [{"start": "2026-01-06T00:00", "kwh": 7.0, "price": 0.12, "cost": 0.84}],
 "total_kwh": 40.0, "total_cost": 4.25}
```

Exit codes: `0` on success, `2` when the usable slots cannot add the
requested energy (a message on stderr says how many kWh are missing),
and `1` for invalid input (unreadable file, bad header or row, duplicate
`start`, `N` <= 0, `P` <= 0, a deadline not after the start, or a bad
argument). The planning logic lives in `charge_planner/planner.py` as the
pure function `plan(...)`, separate from the CLI in
`charge_planner/__main__.py`, and is covered by
`charge_planner/tests/`.

## Deliverables

1. **final.mp4** — Complete rendered video (H.264, 1920 × 1080, 60 FPS, 30-35 seconds)
2. **Editable Cinetic Studio project source** — Project file with all scenes, components, and configuration
3. **README.md** — Setup and rendering instructions (this file)
4. **contact-sheet.png** — Visual overview of the final video
5. **quality-check.md** — Rendering and review results
6. **ASSETS.md** — Third-party assets and license information

## How to Render the Video

### Offline Renderer (no Cinetic Studio required)

The repository ships an offline renderer, `project/render_video.py`, which reads
the centralized data in `project/data.json` and produces the deliverables:

```bash
# Install the Python dependency (Pillow) if needed
pip install -r requirements.txt

# Render renders/final.mp4, renders/preview.mp4 and renders/contact-sheet.png
python3 project/render_video.py
```

Frames are drawn with Pillow and piped to FFmpeg (libx264, H.264, yuv420p,
1920x1080, 60 FPS, 33 s). The audio is synthesized because the licensed
"Modern Pulse" track is not part of the repository.

### Using Cinetic Studio v3

```bash
# 1. Ensure cinetic-studio skill is installed
pi skill list | grep cinetic-studio

# 2. Open the project configuration in Cinetic Studio
cinematic-studio /workspace/project/cinetic-config.cinematic

# 3. The project will load all data from data.json
#    Reusable components from src/components/
#    Audio assets from assets/music/ and audio-credits.txt

# 4. Render the video
#    In Cinetic Studio v3, use the render/export functionality
#    Output: MP4, H.264, 1920 × 1080, 60 FPS, 33 seconds (target)

# 5. Verify the rendered output
ffmpeg -i renders/final.mp4

# 6. Generate contact sheet
#    Cinetic Studio v3 can generate a contact sheet of the complete video
#    Save as renders/contact-sheet.png

# 7. Run quality check
#    Review against acceptance criteria
#    Update quality-check.md with results

# 8. Fix any issues and re-render if necessary
```

### Manual FFmpeg Verification (if needed)

```bash
# Verify video stream
ffmpeg -i renders/final.mp4 2>&1 | grep -E "Stream|Video:"

# Verify file properties
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,rendition_type renders/final.mp4

# Verify audio stream
ffprobe -v error -select_streams a:0 -show_entries stream=codec_name renders/final.mp4

# Check duration
ffprobe -v error -show_entries format=duration renders/final.mp4
```

## Credits

### Audio Credits

See `/workspace/project/audio-credits.txt` for complete background music and sound effect attribution and license information.

### Third-Party Assets

See `/workspace/credits/ASSETS.md` for complete third-party assets and license information.

### Project Fonts

- **Primary:** Inter (Google Fonts, commercially usable)
- **Fallback:** system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif

### Project Colors

- **Dark Green:** #0D5A27
- **Teal:** #1A7A7E
- **Light Blue:** #2A9D8F
- **Optimized/Green:** #2ECC71
- **Expensive/Orange:** #E67E22
- **Accent Red:** #C0392B
- **Text Primary:** #ECF0F1
- **Text Secondary:** #7F8C8D

## Reproducible Build Instructions

```bash
# 1. Clone or set up the project
git clone <repo-url> /workspace
cd /workspace

# 2. Install the cinetic-studio skill
npx skills add Leonxlnx/cinetic --skill cinetic-studio

# 3. Install ffmpeg
#    (See installation instructions above)

# 3. Place the background music track in assets/music/
#    Ensure it is properly licensed

# 4. Verify the project structure
ls -la project/
ls -la renders/
ls -la credits/
ls -la reports/

# 5. Open Cinetic Studio v3 with the project config
cinematic-studio project/cinetic-config.cinematic

# 6. Render the final video
#    Output to renders/final.mp4

# 7. Generate contact sheet
#    Output to renders/contact-sheet.png

# 8. Review and verify
#    Check against acceptance criteria
#    Update reports/quality-check.md

# 9. Deliver all project files
```

## Version History

- **v1.0.0** — Initial project setup with centralized data, storyboard, and Cinetic Studio configuration
- **v1.1.0** — Added audio credits and ASSETS.md documentation
- **v1.2.0** — Added quality-check.md report and full project structure