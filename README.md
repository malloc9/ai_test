# Price-Optimized Charging Infographic Video Project

## Project Structure

```
/workspace/
├── README.md                 # This file
├── project/
│   ├── data.json             # Centralized storyboard/content/data configuration
│   ├── storyboard.py         # Timed storyboard with all on-screen text and narrative
│   ├── cinetic-config.cinematic  # Cinetic Studio v3 project configuration
│   ├── audio-credits.txt     # Music and sound-effect attribution/credits
│   └── assets/               # (to be populated - icons, illustrations, exported assets)
├── src/
│   └── components/           # Reusable chart, timeline and charging-schedule components
└── assets/
    └── music/                # Background music track (to be licensed and placed here)
```

## Project Overview

This project creates an infographic video (30–35 seconds) explaining SmartCharge's Price-Optimized Charging feature using Cinetic Studio v3. The video demonstrates how EV owners can reduce charging costs by automatically selecting the cheapest electricity-price periods.

### Key Features Demonstrated

1. **Electricity price visualization** - 12 hourly periods with varying prices
2. **SmartCharge optimization** - Automatically selecting the 6 cheapest hours
3. **Charging schedule comparison** - Immediate vs. price-optimized strategies
4. **19.7% average price reduction** - Comparison of 67.5 vs 54.17 average price index

### Scenes (0–35 seconds)

| Scene | Time | Topic |
|-------|------|-------|
| 1 | 0–5s | Electricity prices change throughout the day |
| 2 | 5–10s | SmartCharge automatically finds cheapest periods |
| 3 | 10–16s | User defines charging requirements (19:00–07:00, 6 hours needed) |
| 4 | 16–26s | Optimization process and selected periods |
| 5 | 26–31s | Strategy comparison: immediate vs. price-optimized |
| 6 | 31–35s | Closing with SmartCharge branding |

### Acceptance Criteria (all must pass)

- Video duration between 30 and 35 seconds
- SmartCharge branding and color palette consistent throughout
- 12-hour charging window correctly represented
- All 12 sample price values displayed correctly
- Exactly six cheapest hourly periods selected
- Selected periods match specified schedule (21:00–22:00, 22:00–23:00, 23:00–00:00, 00:00–01:00, 01:00–02:00, 03:00–04:00)
- Comparison correctly shows 67.5 versus 54.17 average price index
- Displayed saving is approximately 19.7%
- Illustrative-data disclaimer visible
- All text readable and correctly timed
- Audio properly licensed and balanced
- Final video and editable project delivered

### Centralized Data

All displayed text and numerical data is stored in `/workspace/project/data.json` for easy updates and reference by Cinetic Studio components.

### How to Use

1. Open `/workspace/project/cinetic-config.cinematic` in Cinetic Studio v3
2. The project configuration references all data from `data.json`
3. Reusable components are in `src/components/`
4. Audio assets should be placed in `assets/music/` with references in `audio-credits.txt`
5. Review against acceptance criteria before final export