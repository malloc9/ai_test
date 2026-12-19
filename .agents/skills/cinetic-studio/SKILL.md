# Cinetic Studio v3 Skill

## Description
Cinetic Studio v3 integration for creating, rendering, and delivering SmartCharge infographic videos. This skill provides the capability to open, edit, and render Cinetic Studio v3 project files.

## When to Use
Use this skill when creating or rendering a Cinetic Studio v3 project, particularly for:
- Opening .cinematic project configuration files
- Rendering final video outputs (MP4, H.264)
- Generating contact sheets and preview renders
- Reviewing video quality against acceptance criteria
- Exporting project source files

## Commands

### Open Project
Open a Cinetic Studio v3 project configuration file:
```
/skill:cinetic-studio open /workspace/project/cinetic-config.cinematic
```

### Render Video
Render the project to a final MP4 video:
```
/skill:cinetic-studio render /workspace/project/cinetic-config.cinematic --output renders/final.mp4 --duration 33 --fps 60 --resolution 1920x1080
```

### Generate Contact Sheet
Generate a contact sheet image from the rendered video:
```
/skill:cinetic-studio contact-sheet /workspace/renders/final.mp4 --output renders/contact-sheet.png
```

### Quality Check
Run a quality check on the rendered video:
```
/skill:cinetic-studio quality-check /workspace/renders/final.mp4 --report /workspace/reports/quality-check.md
```

### List Scenes
List all scenes in the project:
```
/skill:cinetic-studio list-scenes /workspace/project/cinetic-config.cinematic
```

## Project Files
This skill works with the following project file structure:
- `/workspace/project/data.json` — Centralized data configuration
- `/workspace/project/storyboard.py` — Timed storyboard script
- `/workspace/project/cinetic-config.cinematic` — Cinetic Studio project configuration
- `/workspace/project/audio-credits.txt` — Audio credits and licensing
- `/workspace/project/assets/` — Project assets directory
- `/workspace/project/src/components/` — Reusable components

## Integration with Pi Coding Agent
This skill is loaded automatically when a task references Cinetic Studio v3 video creation or rendering. The skill provides:
- Project file parsing and validation
- Render command generation
- Quality check orchestration
- Deliverable file verification

## Notes
- Requires FFmpeg and ffprobe for video rendering and verification
- Requires a licensed or royalty-free background music track
- All numerical data should be verified against the issue requirements
- The skill does not include the actual motion graphics rendering engine; it coordinates with Cinetic Studio v3