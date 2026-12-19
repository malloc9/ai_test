#!/usr/bin/env python
"""Storyboard and script for Price-Optimized Charging infographic video.

This file contains the complete timed storyboard, all on-screen text,
and narrative structure for the 30-35 second Cinetic Studio v3 video.
"""

import json
from datetime import timedelta

# Load centralized data
with open("/workspace/project/data.json") as f:
    data = json.load(f)

# --- HELPER FUNCTIONS ---
def scene(time_range, message, **kwargs):
    """Define a scene with time range and message."""
    return {
        "time_range": time_range,
        "message": message,
        **kwargs
    }

def text(primary, secondary=None, disclaimer=None):
    """Define on-screen text block."""
    result = {"primary": primary}
    if secondary:
        result["secondary"] = secondary
    if disclaimer:
        result["disclaimer"] = disclaimer
    return result

# --- CENTRALIZED CONTENT ---
# Scene 1: The problem (0-5s)
SCENE_1_TEXT = text(
    primary="Electricity prices change throughout the day.",
    secondary="Why charge when electricity is expensive?"
)

# Scene 2: Introduce SmartCharge (5-10s)
SCENE_2_TEXT = text(
    primary="Let SmartCharge find the best time to charge.",
    secondary="Price-Optimized Charging"
)

# Scene 3: Define charging requirements (10-16s)
SCENE_3_TEXT_PRIMARY = "12 hours available."
SCENE_3_TEXT_SECONDARY = "6 cheapest hours selected."
SCENE_3_TEXT_THIRD = "Charging automatically follows the best prices."

# Scene 5: Show the benefit (26-31s)
SCENE_5_TEXT_PRIMARY_1 = "Same charging time. Lower electricity cost."
SCENE_5_TEXT_PRIMARY_2 = "19.7% lower average price"
SCENE_5_TEXT_DISCLAIMER = "Illustrative example based on normalized price indices. Actual savings depend on market prices, tariffs and charging conditions."

# Scene 6: Closing (31-35s)
SCENE_6_TEXT_PRIMARY_1 = "Your car is ready when you are."
SCENE_6_TEXT_PRIMARY_2 = "SmartCharge — Smarter charging. Lower costs."
SCENE_6_WEBSITE = "https://smartcharge.it.com/en/smart-charging/"

# Price data for 12 hourly periods (19:00-07:00)
PRICE_DATA = [
    {"hour": "19:00-20:00", "priceIndex": 72, "expensive": True},
    {"hour": "20:00-21:00", "priceIndex": 68, "expensive": True},
    {"hour": "21:00-22:00", "priceIndex": 45, "expensive": False},
    {"hour": "22:00-23:00", "priceIndex": 42, "expensive": False},
    {"hour": "23:00-00:00", "priceIndex": 40, "expensive": False},
    {"hour": "00:00-01:00", "priceIndex": 38, "expensive": False},
    {"hour": "01:00-02:00", "priceIndex": 35, "expensive": False},
    {"hour": "02:00-03:00", "priceIndex": 50, "expensive": True},
    {"hour": "03:00-04:00", "priceIndex": 33, "expensive": False},
    {"hour": "04:00-05:00", "priceIndex": 60, "expensive": True},
    {"hour": "05:00-06:00", "priceIndex": 65, "expensive": True},
    {"hour": "06:00-07:00", "priceIndex": 70, "expensive": True},
]

# Cheapest 6 hours (selected periods)
CHEAPEST_HOURS = [
    "21:00-22:00",
    "22:00-23:00",
    "23:00-00:00",
    "00:00-01:00",
    "01:00-02:00",
    "03:00-04:00"
]

# Charging strategies
STRATEGY_A = {
    "name": "Immediate Charging",
    "start": "19:00",
    "duration": "6 consecutive hours",
    "averagePrice": 67.5,
    "periods": list(range(6))  # first 6 hours: 19:00-20:00 through 00:00-01:00
}

STRATEGY_B = {
    "name": "Price-Optimized Charging",
    "start": "21:00",
    "duration": "6 cheapest hours within window",
    "averagePrice": 54.17,
    "periods": [3, 4, 5, 6, 7, 9]  # indices for cheapest hours in our data
}

# --- TIMED STORYBOARD ---
STORYBOARD = [

    # Scene 1 — The problem (0–5 seconds)
    scene(
        time_range="0-5",
        message="Electricity prices change throughout the day.",
        text=SCENE_1_TEXT,
        visualElements=[
            "simplified EV connected to charging station",
            "animated electricity-price chart appearing",
            "chart fluctuates showing expensive and inexpensive periods",
            "red/orange and green indicators highlighting changing prices"
        ]
    ),

    # Scene 2 — Introduce SmartCharge (5–10 seconds)
    scene(
        time_range="5-10",
        message="SmartCharge automatically finds the cheapest charging periods.",
        text=SCENE_2_TEXT,
        visualElements=[
            "transition from price chart to SmartCharge interface concept",
            "charging schedule being generated",
            "expensive periods marked red/orange",
            "affordable periods highlighted green",
            "visual connection between electricity prices and charging schedule"
        ]
    ),

    # Scene 3 — Define the charging requirements (10–16 seconds)
    scene(
        time_range="10-16",
        message="The user decides when the vehicle needs to be ready.",
        visualElements=[
            "horizontal 24-hour timeline, focusing on charging window",
            "vehicle being plugged in at 19:00",
            "required departure time at 07:00",
            "vehicle needs approximately 6 hours of charging",
            "12 hourly periods displayed as vertical bars",
            "bar height represents relative electricity price",
            "expensive periods orange/red, affordable periods green",
            "price bars appearing one after another (animated)",
            "optimization process scanning entire timeline",
            "six cheapest hours highlighted (non-consecutive)",
            "selected periods connected to separate charging schedule below price chart",
            "demonstration that charging does not necessarily happen immediately after plugging in"
        ],
        parameters={
            "plugInTime": "19:00",
            "departureTime": "07:00",
            "availableWindow": "12 hours",
            "requiredDuration": "6 hours"
        },
        hourlyPeriods=PRICE_DATA,
        cheapestHours=CHEAPEST_HOURS,
        onScreenText=[
            SCENE_3_TEXT_PRIMARY,
            SCENE_3_TEXT_SECONDARY,
            SCENE_3_TEXT_THIRD
        ]
    ),

    # Scene 4 — (Transitional, implied between 16-26s, content optimization process)
    # This scene bridges the definition of requirements to the comparison

    # Scene 5 — Show the benefit (26–31 seconds)
    scene(
        time_range="26-31",
        message="Compare two charging strategies using the same illustrative price data.",
        strategyA=STRATEGY_A,
        strategyB=STRATEGY_B,
        visualElements=[
            "two side-by-side charging schedules",
            "immediate strategy with six consecutive periods (19:00-01:00)",
            "optimized strategy with six selected periods (21:00-01:00 non-consecutive)",
            "optimized result animated and percentage difference revealed"
        ],
        onScreenText=[
            text(primary=SCENE_5_TEXT_PRIMARY_1, secondary=SCENE_5_TEXT_PRIMARY_2),
            text(disclaimer=SCENE_5_TEXT_DISCLAIMER)
        ]
    ),

    # Scene 6 — Closing (31–35 seconds)
    scene(
        time_range="31-35",
        message="Closing scene",
        visualElements=[
            "return to SmartCharge visual identity",
            "completed charging schedule displayed",
            "EV with full battery, ready to depart",
            "SmartCharge logo and website"
        ],
        onScreenText=[
            text(primary=SCENE_6_TEXT_PRIMARY_1, secondary=SCENE_6_TEXT_PRIMARY_2),
            website=SCENE_6_WEBSITE
        ]
    ),
]

# --- PROJECT METADATA ---
PROJECT_METADATA = {
    "title": data["projectName"],
    "duration": data["duration"],
    "format": data["format"],
    "visualIdentity": data["visualIdentity"],
    "audio": data["audio"],
    "deliverables": data["deliverables"],
    "acceptanceCriteria": data["acceptanceCriteria"],
    "totalScenes": len(STORYBOARD),
    "centralizedDataFile": "/workspace/project/data.json"
}

# Export for use by Cinetic Studio pipeline
if __name__ == "__main__":
    print(f"Project: {PROJECT_METADATA['title']}")
    print(f"Scenes: {PROJECT_METADATA['totalScenes']}")
    print(f"Duration: {PROJECT_METADATA['duration']['min']}-{PROJECT_METADATA['duration']['max']}s")
    print(f"Centralized data: {PROJECT_METADATA['centralizedDataFile']}")
    print("\nStoryboard summary:")
    for i, scene in enumerate(STORYBOARD):
        print(f"  Scene {i+1}: {scene['time_range']} - {scene['message']}")