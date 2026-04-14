#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test ElevenLabs API key functionality
"""

import os
import sys
import logging
import requests
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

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
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        logging.error("ELEVENLABS_API_KEY not found in environment variables")
        print("ELEVENLABS_API_KEY not found. Please set it in your .env file.")
        return 1
    
    # Test ElevenLabs API
    try:
        # Get voices endpoint
        url = "https://api.elevenlabs.io/v1/voices"
        
        # Request headers
        headers = {
            "Accept": "application/json",
            "xi-api-key": api_key
        }
        
        # Make the request
        response = requests.get(url, headers=headers)
        
        # Check if the request was successful
        if response.status_code == 200:
            voices = response.json().get("voices", [])
            logging.info(f"Found {len(voices)} voices")
            
            # Print voice information
            print(f"Found {len(voices)} voices:")
            for voice in voices:
                print(f"- {voice.get('name')} (ID: {voice.get('voice_id')})")
            
            print("\nAPI key is valid and working!")
            return 0
        else:
            logging.error(f"API error: {response.status_code} - {response.text}")
            print(f"API error: {response.status_code} - {response.text}")
            return 1
            
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        print(f"Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
