#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Jemma Simmons AI Presenter - Run Script
This is a convenience script to run the AI presenter.
"""

import sys
import json
from main import main

def display_hotkeys():
    """Display available hotkeys to the user"""
    try:
        # Load config to get hotkey settings
        with open("config.json", "r") as f:
            config = json.load(f)
        
        # Get hotkeys from config
        mute_hotkey = config.get("mute_hotkey", "space")
        elevator_pitch_hotkey = config.get("elevator_pitch", {}).get("hotkey", "ctrl+p")
        
        # Display hotkey information
        print("\n" + "=" * 50)
        print("JEMMA SIMMONS AI PRESENTER - HOTKEYS")
        print("=" * 50)
        print(f"  SPACEBAR or '{mute_hotkey}': Mute/Unmute Jemma")
        print(f"  '{elevator_pitch_hotkey}': Start Elevator Pitch Mode")
        print("  LEFT/RIGHT ARROW: Navigate slides")
        print("  ESC: Exit program")
        print("=" * 50 + "\n")
    except Exception as e:
        print("Could not load hotkey information.")

if __name__ == "__main__":
    display_hotkeys()
    sys.exit(main())
