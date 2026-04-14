#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test the TTS functionality with presentation content
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from jemma_ai.config import Config
from jemma_ai.presentation import PresentationContext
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
    
    # Create configuration
    config = Config()
    
    # Create presentation context
    context = PresentationContext(config)
    
    # Create TTS instance
    tts = TextToSpeech()
    
    # Get current slide context
    slide_context = context.get_current_context()
    
    # Create test text from slide content
    test_text = f"Let me explain {slide_context.title}. "
    
    if slide_context.bullet_points:
        test_text += f"Here are the key points: {', '.join(slide_context.bullet_points[:2])}"
    
    # Speak test text
    logging.info(f"Speaking slide content: {test_text}")
    tts.speak(test_text)
    
    # Clean up
    tts.cleanup()
    logging.info("Test completed")

if __name__ == "__main__":
    main()
