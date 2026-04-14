#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Speech processing module for the Jemma Simmons AI Presenter
"""

import os
import logging
import random
import openai

class SpeechProcessor:
    """Speech processor for transcribing audio"""
    
    def __init__(self, test_mode=False):
        """Initialize the Speech Processor
        
        Args:
            test_mode (bool, optional): Whether to run in test mode. Defaults to False.
        """
        self.test_mode = test_mode
        
        if not test_mode:
            try:
                # Initialize OpenAI client for Whisper API
                self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
                logging.info("Speech processor initialized")
            except Exception as e:
                logging.error(f"Error initializing speech processor: {str(e)}")
                raise
        else:
            logging.info("Test mode: Using mock transcription")
            self.client = None
    
    def transcribe(self, audio_data):
        """Transcribe audio data
        
        Args:
            audio_data (bytes): Audio data to transcribe
            
        Returns:
            str: Transcription text
        """
        if self.test_mode:
            return self._get_mock_transcription()
            
        try:
            # Save audio data to temporary file with proper WAV headers
            import wave
            import io
            import tempfile
            
            # Create a temporary file with a .wav extension
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_wav:
                temp_file = temp_wav.name
            
            # Write WAV file with proper headers
            with wave.open(temp_file, 'wb') as wf:
                wf.setnchannels(1)  # Mono
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(16000)  # 16kHz
                wf.writeframes(audio_data)
            
            # Transcribe using Whisper API
            with open(temp_file, "rb") as f:
                response = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f
                )
            
            # Clean up temporary file
            os.remove(temp_file)
            
            # Return transcription text
            return response.text
            
        except Exception as e:
            logging.error(f"Error transcribing audio: {str(e)}")
            return ""
    
    def _get_mock_transcription(self):
        """Get a mock transcription for testing
        
        Returns:
            str: Mock transcription
        """
        mock_transcriptions = [
            "What is nutrigenomics?",
            "How does this relate to personalized nutrition?",
            "What are some practical applications?",
            "Is there evidence to support these claims?",
            "Can you summarize this presentation?",
            "Next slide please",
            "Go back to the previous slide",
            "Thank you for the information"
        ]
        
        return random.choice(mock_transcriptions)
