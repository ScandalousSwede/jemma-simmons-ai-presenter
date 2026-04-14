#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test the British voice functionality with ElevenLabs
"""

import os
import sys
import logging
import requests
import tempfile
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
    
    # British female voice ID
    voice_id = "rfkTsdZrVWEVhDycUYn9"
    
    # Test text
    test_text = "Hello, I'm Jemma Simmons, and I'll be your AI co-presenter today. I'm here to help explain the fascinating world of nutrigenomics."
    
    try:
        # ElevenLabs API endpoint
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        
        # Request headers
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": api_key
        }
        
        # Request body
        data = {
            "text": test_text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
        
        print(f"Testing British voice with text: '{test_text}'")
        print("Sending request to ElevenLabs API...")
        
        # Make the request
        response = requests.post(url, json=data, headers=headers)
        
        # Check if the request was successful
        if response.status_code == 200:
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
                temp_file_path = temp_file.name
                temp_file.write(response.content)
            
            print(f"Audio generated successfully and saved to {temp_file_path}")
            
            # Play the audio
            os.system(f'start "" "{temp_file_path}"')
            print("Playing audio... (close the media player when done)")
            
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
