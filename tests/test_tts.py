#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test the ElevenLabs TTS functionality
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
    test_text = "Hello, I am your AI co-presenter for today's nutrition presentation. I'll be helping you understand the fascinating field of nutrigenomics."
    
    # Speak test text
    logging.info(f"Speaking: {test_text}")
    tts.speak(test_text)
    
    # Clean up
    tts.cleanup()
    logging.info("Test completed")

if __name__ == "__main__":
    main()
