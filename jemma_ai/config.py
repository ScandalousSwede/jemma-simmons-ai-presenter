#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Configuration module for the Jemma Simmons AI Presenter
"""

import os
import json
import pyaudio
import logging
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class Config:
    """Configuration for the AI Presenter"""
    
    def __init__(self, test_mode=False):
        """Initialize configuration
        
        Args:
            test_mode (bool, optional): Whether to run in test mode. Defaults to False.
        """
        # Environment variables
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
        
        # Test mode
        self.TEST_MODE = test_mode
        
        # Audio settings
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000
        self.CHUNK_SIZE = 2048
        self.SILENCE_THRESHOLD = 500
        self.SPEECH_TIMEOUT = 2.0  # seconds
        self.BUFFER_SECONDS = 3.0  # Buffer size for audio processing
        
        # Anti-interruption settings
        self.RESPONSE_DELAY = 1.5  # Seconds to wait before responding
        self.MIN_SPEECH_DURATION = 1.0  # Minimum duration of speech to process
        self.PAUSE_DETECTION_THRESHOLD = 0.8  # Seconds of silence to consider a pause
        self.INTERRUPTION_PREVENTION = True  # Enable interruption prevention
        
        # Hotkeys
        self.MUTE_HOTKEY = "space"  # Hotkey to mute/unmute the AI
        
        # GPT settings
        self.GPT_MODEL = "gpt-4o"
        self.GPT_TEMPERATURE = 0.7
        self.GPT_MAX_TOKENS = 300
        
        # Presentation settings
        self.MAX_CONTEXT_LENGTH = 10
        
        # OpenAI settings
        self.OPENAI_MODEL = "gpt-4o"
        
        # API Keys
        self.ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")

        # Presentation settings
        self.PRESENTATION_FILE = "Nutritional_Genomics.pptx"
        
        # Response settings
        self.MAX_RESPONSE_LENGTH = 100
        self.CONFIDENCE_THRESHOLD = 0.7
        
        # ElevenLabs TTS Configuration
        self.USE_ELEVENLABS = True
        self.VOICE_ID = "rfkTsdZrVWEVhDycUYn9"  # British female voice
        self.ELEVENLABS_VOICE_ID = self.VOICE_ID  # For backward compatibility
        
        # Personality Settings
        self.VOICE_PLAYFULNESS = 0.7
        
        # Timing Parameters
        self.MAX_LATENCY_SECONDS = 2.0
        self.PAUSE_THRESHOLD = 1.5
        self.RESPONSE_TIMEOUT = 0.5  # Time to wait before canceling response
        
        # Audio Processing
        self.NOISE_REDUCTION = True
        self.AUDIO_GAIN = 1.0
        
        # System prompt for AI
        self.SYSTEM_PROMPT = (
            "You are Jemma Simmons, an AI co-presenter specializing in nutritional genomics. "
            "You should provide clear, concise explanations and relevant examples. "
            "Keep responses focused and engaging. When appropriate, ask rhetorical questions "
            "to maintain audience engagement."
        )
        
        # Elevator Pitch Mode settings
        self.ELEVATOR_PITCH_ENABLED = True
        self.ELEVATOR_PITCH_HOTKEY = "ctrl+p"
        self.ELEVATOR_PITCH_COMMAND = "run elevator pitch mode"
        self.ELEVATOR_PITCH_TIMEOUT = 90  # Maximum duration in seconds
        self.INACTIVITY_TIMEOUT = 300  # Trigger elevator pitch after 5 minutes of inactivity (0 to disable)
        
        # Load custom configuration from config.json if available
        self._load_custom_config()
    
    def _load_custom_config(self):
        """Load custom configuration from config.json"""
        try:
            config_path = Path("config.json")
            if config_path.exists():
                with open(config_path, "r") as f:
                    custom_config = json.load(f)
                
                # Update voice settings
                if "voice" in custom_config:
                    self.VOICE_ID = custom_config["voice"]
                    self.ELEVENLABS_VOICE_ID = self.VOICE_ID
                
                # Update playfulness
                if "playfulness" in custom_config:
                    self.VOICE_PLAYFULNESS = float(custom_config["playfulness"])
                
                # Update confidence threshold
                if "confidence_threshold" in custom_config:
                    self.CONFIDENCE_THRESHOLD = float(custom_config["confidence_threshold"])
                
                # Update max response length
                if "max_response_length" in custom_config:
                    self.MAX_RESPONSE_LENGTH = int(custom_config["max_response_length"])
                
                # Update OpenAI settings
                if "openai" in custom_config:
                    openai_config = custom_config["openai"]
                    
                    if "model" in openai_config:
                        self.GPT_MODEL = openai_config["model"]
                        self.OPENAI_MODEL = openai_config["model"]
                    
                    if "temperature" in openai_config:
                        self.GPT_TEMPERATURE = float(openai_config["temperature"])
                    
                    if "max_tokens" in openai_config:
                        self.GPT_MAX_TOKENS = int(openai_config["max_tokens"])
                    
                    if "system_prompt" in openai_config:
                        self.SYSTEM_PROMPT = openai_config["system_prompt"]
                
                # Update elevator pitch settings
                if "elevator_pitch" in custom_config:
                    pitch_config = custom_config["elevator_pitch"]
                    
                    if "enabled" in pitch_config:
                        self.ELEVATOR_PITCH_ENABLED = bool(pitch_config["enabled"])
                    
                    if "hotkey" in pitch_config:
                        self.ELEVATOR_PITCH_HOTKEY = pitch_config["hotkey"]
                    
                    if "command" in pitch_config:
                        self.ELEVATOR_PITCH_COMMAND = pitch_config["command"]
                    
                    if "timeout" in pitch_config:
                        self.ELEVATOR_PITCH_TIMEOUT = int(pitch_config["timeout"])
                    
                    if "inactivity_timeout" in pitch_config:
                        self.INACTIVITY_TIMEOUT = int(pitch_config["inactivity_timeout"])
                
                # Update anti-interruption settings
                if "anti_interruption" in custom_config:
                    anti_interruption_config = custom_config["anti_interruption"]
                    
                    if "response_delay" in anti_interruption_config:
                        self.RESPONSE_DELAY = float(anti_interruption_config["response_delay"])
                    
                    if "min_speech_duration" in anti_interruption_config:
                        self.MIN_SPEECH_DURATION = float(anti_interruption_config["min_speech_duration"])
                    
                    if "pause_detection_threshold" in anti_interruption_config:
                        self.PAUSE_DETECTION_THRESHOLD = float(anti_interruption_config["pause_detection_threshold"])
                    
                    if "interruption_prevention" in anti_interruption_config:
                        self.INTERRUPTION_PREVENTION = bool(anti_interruption_config["interruption_prevention"])
                
                # Update mute hotkey
                if "mute_hotkey" in custom_config:
                    self.MUTE_HOTKEY = custom_config["mute_hotkey"]
                
                logging.info("Loaded custom configuration from config.json")
        except Exception as e:
            logging.error(f"Error loading custom configuration: {e}")
    
    def save_config(self):
        """Save configuration to config.json"""
        try:
            config = {
                "voice": self.VOICE_ID,
                "playfulness": self.VOICE_PLAYFULNESS,
                "confidence_threshold": self.CONFIDENCE_THRESHOLD,
                "max_response_length": self.MAX_RESPONSE_LENGTH,
                "openai": {
                    "model": self.GPT_MODEL,
                    "temperature": self.GPT_TEMPERATURE,
                    "max_tokens": self.GPT_MAX_TOKENS,
                    "system_prompt": self.SYSTEM_PROMPT
                },
                "elevator_pitch": {
                    "enabled": self.ELEVATOR_PITCH_ENABLED,
                    "hotkey": self.ELEVATOR_PITCH_HOTKEY,
                    "command": self.ELEVATOR_PITCH_COMMAND,
                    "timeout": self.ELEVATOR_PITCH_TIMEOUT,
                    "inactivity_timeout": self.INACTIVITY_TIMEOUT
                },
                "anti_interruption": {
                    "response_delay": self.RESPONSE_DELAY,
                    "min_speech_duration": self.MIN_SPEECH_DURATION,
                    "pause_detection_threshold": self.PAUSE_DETECTION_THRESHOLD,
                    "interruption_prevention": self.INTERRUPTION_PREVENTION
                },
                "mute_hotkey": self.MUTE_HOTKEY
            }
            
            with open("config.json", "w") as f:
                json.dump(config, f, indent=4)
            
            logging.info("Saved configuration to config.json")
            return True
        except Exception as e:
            logging.error(f"Error saving configuration: {e}")
            return False
