#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Text-to-speech module for the Jemma Simmons AI Presenter
"""

import os
import logging
import requests
import tempfile
import time
import winsound
from mutagen.mp3 import MP3
from pathlib import Path

class TextToSpeech:
    """Text-to-speech processor using ElevenLabs API"""
    
    def __init__(self, config):
        """Initialize the TTS processor
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.test_mode = config.TEST_MODE
        self.temp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "temp")
        self.api_key = config.ELEVENLABS_API_KEY
        self.voice_id = config.VOICE_ID
        self.use_elevenlabs = config.USE_ELEVENLABS
        self.is_speaking = False
        
        # Create temp directory if it doesn't exist
        if not os.path.exists(self.temp_dir):
            os.makedirs(self.temp_dir)
            
        logging.info("Text-to-speech processor initialized")
    
    def speak(self, text):
        """Convert text to speech and play it
        
        Args:
            text (str): Text to speak
            
        Returns:
            str: Path to the audio file or None if failed
        """
        if not text:
            logging.warning("Empty text provided to TTS")
            return None
            
        # Generate a unique filename
        timestamp = int(time.time())
        
        if self.use_elevenlabs and self.api_key:
            # Use ElevenLabs API
            output_file = os.path.join(self.temp_dir, f"tts_{timestamp}.mp3")
            success = self._text_to_speech(text, output_file)
        else:
            # Use fallback TTS (Windows Speech Synthesis)
            output_file = os.path.join(self.temp_dir, f"tts_{timestamp}.wav")
            success = self._fallback_speak(text, output_file)
        
        if success:
            # Play the audio
            self.is_speaking = True
            self._play_audio(output_file)
            self.is_speaking = False
            
            # Clean up the audio file
            self._cleanup_audio_file(output_file)
            
            return output_file
        else:
            logging.error("Failed to convert text to speech")
            return None
    
    def _fallback_speak(self, text, output_file=None):
        """Fallback method when ElevenLabs API fails
        
        Args:
            text (str): Text to speak
            output_file (str, optional): Path to save audio file. If None, no file is saved.
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logging.info("Using fallback TTS (Windows Speech Synthesis)")
            
            if self.test_mode and output_file:
                # In test mode, just create an empty file
                with open(output_file, "wb") as f:
                    f.write(b"Test audio content")
                return True
            
            # Escape single quotes in the text for PowerShell
            escaped_text = text.replace("'", "''")
            
            if output_file:
                # Escape backslashes in the file path for PowerShell
                escaped_file_path = output_file.replace("\\", "\\\\")
                
                # Save to file using PowerShell
                ps_cmd = (
                    f'Add-Type -AssemblyName System.Speech; '
                    f'$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
                    f'$synth.SetOutputToWaveFile(\'{escaped_file_path}\'); '
                    f'$synth.Speak(\'{escaped_text}\'); '
                    f'$synth.Dispose()'
                )
                os.system(f'powershell -command "{ps_cmd}"')
            else:
                # Just speak without saving
                os.system(f'powershell -command "Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak(\'{escaped_text}\')"')
            
            # Wait for the speech to finish (rough estimate)
            time.sleep(len(text) * 0.08)  # Rough estimate: 80ms per character
            
            return True
            
        except Exception as e:
            logging.error(f"Error in fallback TTS: {str(e)}")
            return False
    
    def _text_to_speech(self, text, output_file):
        """Convert text to speech using ElevenLabs API
        
        Args:
            text (str): Text to convert
            output_file (str): Path to save audio file
        
        Returns:
            bool: True if successful, False otherwise
        """
        if self.test_mode:
            # In test mode, just create an empty file
            with open(output_file, "wb") as f:
                f.write(b"Test audio content")
            return True
            
        try:
            # ElevenLabs API endpoint
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}"
            
            # Request headers
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            # Request body
            data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75
                }
            }
            
            # Make the request
            response = requests.post(url, json=data, headers=headers)
            
            # Check if the request was successful
            if response.status_code == 200:
                # Save the audio file
                with open(output_file, "wb") as f:
                    f.write(response.content)
                logging.info(f"TTS successful, saved to {output_file}")
                return True
            else:
                logging.error(f"ElevenLabs API error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logging.error(f"Error in TTS API call: {str(e)}")
            return False
    
    def _play_audio(self, audio_file):
        """Play audio file using system default player
        
        Args:
            audio_file (str): Path to audio file
        """
        if not audio_file or not os.path.exists(audio_file):
            logging.warning(f"Audio file does not exist: {audio_file}")
            return
            
        try:
            # Check file extension
            if audio_file.lower().endswith('.wav'):
                # Use winsound for WAV files
                logging.info(f"Playing WAV file with winsound: {audio_file}")
                winsound.PlaySound(audio_file, winsound.SND_FILENAME)
                logging.info("WAV playback completed")
            else:
                # Use the system's default media player for other formats
                logging.info(f"Playing audio file with default player: {audio_file}")
                os.system(f'start "" "{audio_file}"')
                
                # Get audio duration if it's an MP3 file
                if audio_file.lower().endswith('.mp3'):
                    try:
                        audio = MP3(audio_file)
                        duration = audio.info.length
                        # Add a small buffer to ensure playback completes
                        time.sleep(duration + 0.5)
                    except Exception as e:
                        # If we can't get the duration, use a rough estimate
                        logging.warning(f"Could not determine audio duration: {str(e)}")
                        time.sleep(3)  # Default wait time
                else:
                    # For other file types, wait a default amount of time
                    time.sleep(3)
                
        except Exception as e:
            logging.error(f"Error playing audio: {str(e)}")
    
    def _cleanup_audio_file(self, audio_file):
        """Clean up audio file after playback
        
        Args:
            audio_file (str): Path to audio file
        """
        if not audio_file:
            return
            
        try:
            if os.path.exists(audio_file):
                os.remove(audio_file)
                logging.info(f"Cleaned up audio file: {audio_file}")
        except Exception as e:
            logging.warning(f"Error cleaning up audio file: {str(e)}")
    
    def cleanup(self):
        """Clean up resources"""
        # Clean up any temporary files
        try:
            for file in os.listdir(self.temp_dir):
                if file.startswith("tts_") and file.endswith(".mp3"):
                    file_path = os.path.join(self.temp_dir, file)
                    try:
                        os.remove(file_path)
                        logging.info(f"Cleaned up temporary file: {file_path}")
                    except Exception as e:
                        logging.warning(f"Error cleaning up file {file_path}: {str(e)}")
        except Exception as e:
            logging.warning(f"Error cleaning up temporary files: {str(e)}")
