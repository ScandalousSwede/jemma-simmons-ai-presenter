#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test the fallback TTS functionality
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from jemma_ai.tts import TextToSpeech

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    """Main function"""
    # Load environment variables
    load_dotenv()
    
    # Create TTS instance
    tts = TextToSpeech()
    
    # Test text
    test_text = "This is a test of the fallback text-to-speech system using Windows Speech Synthesis."
    
    # Call fallback method directly
    logging.info(f"Using fallback TTS to speak: {test_text}")
    tts._fallback_speak(test_text)
    
    # Clean up
    tts.cleanup()
    logging.info("Test completed")

if __name__ == "__main__":
    main()
