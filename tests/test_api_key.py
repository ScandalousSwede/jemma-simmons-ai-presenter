#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test OpenAI API key functionality
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from jemma_ai.brain import GPTBrain

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    """Main function"""
    # Load environment variables
    load_dotenv()
    
    # Check if API key is set
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logging.error("OPENAI_API_KEY not found in environment variables")
        print("OPENAI_API_KEY not found. Please set it in your .env file.")
        return 1
    
    # Try to initialize GPT Brain
    try:
        brain = GPTBrain()
        logging.info("GPT Brain initialized successfully")
        
        # Test connection
        response = brain.generate_response("Hello, are you working?")
        logging.info(f"Response: {response}")
        
        print("API key is valid and working!")
        return 0
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        print(f"Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
