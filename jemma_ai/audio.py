#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Audio management module for the Jemma Simmons AI Presenter
"""

import pyaudio
import logging

class AudioManager:
    """Manages audio input/output streams"""
    
    def __init__(self, config):
        """Initialize the audio manager
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.pyaudio = pyaudio.PyAudio()
        self.is_muted = False
        self._input_stream = None
        self._output_stream = None
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.cleanup()
    
    def get_input_stream(self):
        """Get the audio input stream
        
        Returns:
            PyAudio stream object
        """
        if not self._input_stream:
            try:
                self._input_stream = self.pyaudio.open(
                    format=self.config.FORMAT,
                    channels=self.config.CHANNELS,
                    rate=self.config.RATE,
                    input=True,
                    frames_per_buffer=self.config.CHUNK_SIZE
                )
                logging.info("Audio input stream initialized")
            except Exception as e:
                logging.error(f"Error initializing audio input stream: {str(e)}")
                raise
        
        return self._input_stream
    
    def get_output_stream(self):
        """Get the audio output stream
        
        Returns:
            PyAudio stream object
        """
        if not self._output_stream:
            try:
                self._output_stream = self.pyaudio.open(
                    format=self.config.FORMAT,
                    channels=self.config.CHANNELS,
                    rate=self.config.RATE,
                    output=True,
                    frames_per_buffer=self.config.CHUNK_SIZE
                )
                logging.info("Audio output stream initialized")
            except Exception as e:
                logging.error(f"Error initializing audio output stream: {str(e)}")
                raise
        
        return self._output_stream
    
    def cleanup(self):
        """Clean up audio resources"""
        try:
            if self._input_stream:
                self._input_stream.stop_stream()
                self._input_stream.close()
                self._input_stream = None
                logging.info("Audio input stream closed")
                
            if self._output_stream:
                self._output_stream.stop_stream()
                self._output_stream.close()
                self._output_stream = None
                logging.info("Audio output stream closed")
                
            self.pyaudio.terminate()
            logging.info("PyAudio terminated")
        except Exception as e:
            logging.error(f"Error cleaning up audio resources: {str(e)}")

def list_audio_devices():
    """List all available audio input and output devices"""
    p = pyaudio.PyAudio()
    
    print("Available audio devices:")
    print("------------------------")
    
    for i in range(p.get_device_count()):
        device_info = p.get_device_info_by_index(i)
        print(f"Device {i}: {device_info['name']}")
        print(f"  Input channels: {device_info['maxInputChannels']}")
        print(f"  Output channels: {device_info['maxOutputChannels']}")
        print(f"  Default sample rate: {device_info['defaultSampleRate']}")
        print()
    
    p.terminate()
