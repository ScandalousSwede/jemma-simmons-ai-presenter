#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Jemma Simmons AI Presenter - Main Application
"""

import os
import sys
import logging
import argparse
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_presenter.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def main():
    """Main function"""
    # Load environment variables
    load_dotenv()
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Jemma Simmons AI Presenter')
    parser.add_argument('--test', action='store_true', help='Run in test mode')
    parser.add_argument('--presentation', type=str, help='Path to presentation file')
    parser.add_argument('--device', type=int, help='Audio device index')
    parser.add_argument('--list-devices', action='store_true', help='List audio devices')
    args = parser.parse_args()
    
    # List audio devices if requested
    if args.list_devices:
        from jemma_ai.audio import list_audio_devices
        list_audio_devices()
        return 0
    
    # Import here to avoid circular imports
    from jemma_ai.presenter import AIPresenter
    
    try:
        # Create and start the AI Presenter
        presenter = AIPresenter(
            presentation_path=args.presentation,
            test_mode=args.test,
            device_index=args.device
        )
        
        # Start the presenter
        presenter.start()
        
        return 0
    except KeyboardInterrupt:
        logging.info("Application terminated by user")
        return 0
    except Exception as e:
        logging.error(f"Error in main application: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
