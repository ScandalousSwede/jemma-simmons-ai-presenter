#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
AI Presenter module for the Jemma Simmons AI Presenter
"""

import os
import time
import json
import logging
import threading
import keyboard
import wave
import io
import numpy as np
import random
from typing import List, Dict, Any
from datetime import datetime

from .config import Config
from .presentation import PresentationContext, SlideContext
from .brain import GPTBrain
from .speech import SpeechProcessor
from .tts import TextToSpeech
from .audio import AudioManager

class AIPresenter:
    """AI Co-Presenter for nutrition presentations"""
    
    def __init__(self, presentation_path=None, test_mode=False, device_index=None):
        """Initialize the AI Presenter
        
        Args:
            presentation_path (str, optional): Path to the presentation file. Defaults to None.
            test_mode (bool, optional): Whether to run in test mode. Defaults to False.
            device_index (int, optional): Audio device index. Defaults to None.
        """
        self.presentation_path = presentation_path
        self.test_mode = test_mode
        self.device_index = device_index
        self.muted = False
        self.stop_flag = False
        self.slides = []
        self.current_slide_index = 0
        self.previous_slide_content = ""
        self.context = []
        self.slide_summaries = {}
        self.context_file = "presentation_context.json"
        self.last_interaction_time = time.time()
        self.inactivity_timer_active = False
        
        # Initialize components
        try:
            # Initialize configuration
            self.config = Config(test_mode=test_mode)
            
            # Override presentation path if provided
            if presentation_path:
                self.config.PRESENTATION_FILE = presentation_path
            
            # Initialize GPT Brain
            self.brain = GPTBrain(test_mode=test_mode)
            
            # Initialize Speech Processor
            self.speech_processor = SpeechProcessor(test_mode=test_mode)
            
            # Initialize Text-to-Speech
            self.tts = TextToSpeech(config=self.config)
            
            # Initialize Presentation Context
            self.presentation_context = PresentationContext(self.config)
            
            # Load presentation
            self._load_presentation()
            
            # Load context if available
            self._load_context()
            
            # Generate slide summaries
            self._generate_slide_summaries()
            
            logging.info("AI Presenter initialized successfully")
        except Exception as e:
            logging.error(f"Error initializing AI Presenter: {str(e)}")
            raise
    
    def _load_presentation(self):
        """Load presentation content from PowerPoint file"""
        try:
            # The presentation is already loaded in the presentation_context
            self.slides = self.presentation_context.slides
            logging.info(f"Loaded {len(self.slides)} slides from presentation")
        except Exception as e:
            logging.error(f"Error loading presentation: {str(e)}")
            raise
    
    def _load_context(self):
        """Load saved presentation context from file"""
        try:
            if os.path.exists(self.context_file):
                with open(self.context_file, "r") as f:
                    data = json.load(f)
                    self.context = data.get("context", [])
                    self.slide_summaries = data.get("slide_summaries", {})
                logging.info(f"Loaded context from {self.context_file}")
        except Exception as e:
            logging.warning(f"Error loading context: {str(e)}")
    
    def _save_context(self):
        """Save presentation context to file"""
        try:
            data = {
                "context": self.context,
                "slide_summaries": self.slide_summaries
            }
            with open(self.context_file, "w") as f:
                json.dump(data, f, indent=4)
            logging.info(f"Saved context to {self.context_file}")
        except Exception as e:
            logging.warning(f"Error saving context: {str(e)}")
    
    def _generate_slide_summaries(self):
        """Generate summaries for all slides"""
        try:
            for i, slide in enumerate(self.slides):
                # Skip if summary already exists
                if str(i) in self.slide_summaries:
                    continue
                
                # Combine slide content for summarization
                content = slide.title + "\n"
                for point in slide.bullet_points:
                    content += "- " + point + "\n"
                
                # Generate summary
                summary = self.brain.generate_summary(content)
                self.slide_summaries[str(i)] = summary
                
                # Log progress
                logging.info(f"Generated summary for slide {i+1}/{len(self.slides)}")
            
            # Save context with summaries
            self._save_context()
        except Exception as e:
            logging.warning(f"Error generating slide summaries: {str(e)}")
    
    def _next_slide(self):
        """Move to the next slide"""
        if self.presentation_context.advance_slide():
            self.current_slide_index += 1
            logging.info(f"Advanced to slide {self.current_slide_index + 1}")
            return True
        return False
    
    def _previous_slide(self):
        """Move to the previous slide"""
        if self.presentation_context.previous_slide():
            self.current_slide_index -= 1
            logging.info(f"Moved back to slide {self.current_slide_index + 1}")
            return True
        return False
    
    def _keyboard_listener(self):
        """Listen for keyboard input for slide navigation"""
        try:
            import keyboard
            
            while not self.stop_flag:
                # Next slide: Right arrow or Page Down
                if keyboard.is_pressed('right') or keyboard.is_pressed('page down'):
                    self._next_slide()
                    # Sleep to prevent multiple triggers
                    time.sleep(0.3)
                
                # Previous slide: Left arrow or Page Up
                if keyboard.is_pressed('left') or keyboard.is_pressed('page up'):
                    self._previous_slide()
                    # Sleep to prevent multiple triggers
                    time.sleep(0.3)
                
                # Toggle mute: 'm' or configured mute hotkey (default: spacebar)
                if keyboard.is_pressed('m') or keyboard.is_pressed(self.config.MUTE_HOTKEY):
                    self._toggle_mute()
                    # Sleep to prevent multiple triggers
                    time.sleep(0.3)
                
                # Elevator Pitch Mode: CTRL+P
                if keyboard.is_pressed(self.config.ELEVATOR_PITCH_HOTKEY):
                    self.run_elevator_pitch()
                    # Sleep to prevent multiple triggers
                    time.sleep(0.3)
                
                # Exit: Escape
                if keyboard.is_pressed('esc'):
                    logging.info("Escape key pressed, stopping AI Presenter")
                    self.stop_flag = True
                
                # Sleep to prevent high CPU usage
                time.sleep(0.1)
                
        except Exception as e:
            logging.error(f"Error in keyboard listener: {str(e)}")
    
    def _toggle_mute(self):
        """Toggle mute state"""
        self.muted = not self.muted
        status = "muted" if self.muted else "unmuted"
        logging.info(f"AI Presenter {status}")
        
        # Provide audio feedback if unmuting
        if not self.muted:
            # Brief confirmation when unmuted
            self.tts.speak("I'm listening.")
        else:
            # Visual feedback only when muted to avoid speaking when muted
            print(f"\n[JEMMA IS NOW {status.upper()}]")
    
    def _process_special_commands(self, transcription):
        """Process special commands in transcription
        
        Args:
            transcription (str): Transcribed text
            
        Returns:
            bool: True if a special command was processed, False otherwise
        """
        # Convert to lowercase for case-insensitive matching
        text = transcription.lower()
        
        # Check for elevator pitch mode activation
        if self.config.ELEVATOR_PITCH_COMMAND in text or "start elevator pitch" in text or "elevator pitch" in text:
            self.run_elevator_pitch()
            return True
            
        # Check for navigation commands
        if "next slide" in text or "go to the next slide" in text:
            self._next_slide()
            return True
        
        if "previous slide" in text or "go back" in text or "go to the previous slide" in text:
            self._previous_slide()
            return True
        
        # Check for mute/unmute commands
        if "mute yourself" in text or "be quiet" in text:
            if not self.muted:
                self._toggle_mute()
            return True
        
        if "unmute yourself" in text or "you can speak" in text:
            if self.muted:
                self._toggle_mute()
            return True
        
        return False
    
    def _process_transcription(self, transcription):
        """Process transcription and generate response
        
        Args:
            transcription (str): Transcribed text
        """
        # Skip if muted
        if self.muted:
            logging.info("AI Presenter is muted, skipping response")
            return
        
        # Check for special commands
        if self._process_special_commands(transcription):
            return
        
        try:
            # Get current slide context
            current_slide = self.presentation_context.get_current_context()
            
            # Prepare context for GPT
            context = {
                "slide_title": current_slide.title,
                "bullet_points": current_slide.bullet_points,
                "speaker_notes": current_slide.speaker_notes,
                "slide_number": self.current_slide_index + 1,
                "total_slides": len(self.slides)
            }
            
            # Generate response
            response = self.brain.generate_response(transcription, context)
            
            # Play response
            self._play_response(response)
            
        except Exception as e:
            logging.error(f"Error processing transcription: {str(e)}")
    
    def _play_response(self, response):
        """Play the response
        
        Args:
            response (str): Response to play
        """
        try:
            # Skip if empty response
            if not response:
                return
                
            # Speak the response
            self.tts.speak(response)
            
        except Exception as e:
            logging.error(f"Error playing response: {str(e)}")
    
    def _start_keyboard_listener(self):
        """Start the keyboard listener for slide navigation"""
        try:
            # Start keyboard listener in a separate thread
            keyboard_thread = threading.Thread(target=self._keyboard_listener)
            keyboard_thread.daemon = True
            keyboard_thread.start()
            logging.info("Keyboard listener started")
        except Exception as e:
            logging.error(f"Error starting keyboard listener: {str(e)}")
    
    def _capture_audio(self):
        """Capture audio from microphone
        
        Returns:
            bytes: Audio data
        """
        if self.test_mode:
            # In test mode, return empty audio data
            return b""
            
        try:
            # Initialize audio manager
            with AudioManager(self.config) as audio_manager:
                # Get input stream
                stream = audio_manager.get_input_stream()
                
                # Record audio with speech detection
                frames = []
                silent_chunks = 0
                speech_detected = False
                speech_duration = 0
                
                # Record for the configured buffer duration
                max_chunks = int(self.config.RATE / self.config.CHUNK_SIZE * self.config.BUFFER_SECONDS)
                
                for _ in range(max_chunks):
                    data = stream.read(self.config.CHUNK_SIZE)
                    frames.append(data)
                    
                    # Convert to numpy array for volume calculation
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    volume = np.abs(audio_data).mean()
                    
                    # Check if this chunk contains speech
                    if volume > self.config.SILENCE_THRESHOLD:
                        speech_detected = True
                        silent_chunks = 0
                        speech_duration += self.config.CHUNK_SIZE / self.config.RATE
                    else:
                        silent_chunks += 1
                        # Calculate silence duration
                        silence_duration = silent_chunks * self.config.CHUNK_SIZE / self.config.RATE
                        
                        # If we've detected speech and then a pause, we can stop recording
                        if speech_detected and silence_duration > self.config.PAUSE_DETECTION_THRESHOLD:
                            break
                
                # Convert frames to bytes
                audio_data = b"".join(frames)
                
                # Only return audio data if we detected enough speech
                if speech_detected and speech_duration >= self.config.MIN_SPEECH_DURATION:
                    return audio_data
                else:
                    return b""
                
        except Exception as e:
            logging.error(f"Error capturing audio: {str(e)}")
            return b""
    
    def _transcribe_audio(self, audio_data):
        """Transcribe audio data
        
        Args:
            audio_data (bytes): Audio data to transcribe
            
        Returns:
            str: Transcription text
        """
        if not audio_data:
            return ""
            
        if self.test_mode:
            return self._get_mock_transcription()
            
        try:
            # Transcribe audio using speech processor
            transcription = self.speech_processor.transcribe(audio_data)
            
            if transcription:
                logging.info(f"Transcription: {transcription}")
            
            return transcription
            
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
    
    def _process_audio(self):
        """Process audio in a loop"""
        try:
            while not self.stop_flag:
                # Capture audio
                audio_data = self._capture_audio()
                
                # Transcribe audio
                transcription = self._transcribe_audio(audio_data)
                
                # Process transcription if not empty
                if transcription:
                    # Add delay before responding to prevent interruption
                    if self.config.INTERRUPTION_PREVENTION:
                        logging.info(f"Waiting {self.config.RESPONSE_DELAY} seconds before responding...")
                        time.sleep(self.config.RESPONSE_DELAY)
                    
                    # Process the transcription
                    self._process_transcription(transcription)
                    
                    # Reset inactivity timer
                    self.last_interaction_time = time.time()
                    self.inactivity_timer_active = False
                
                # Check for inactivity to trigger elevator pitch
                self._check_inactivity()
                
                # Sleep briefly to prevent CPU overuse
                time.sleep(0.1)
                
        except Exception as e:
            logging.error(f"Error processing audio: {str(e)}")
            self.stop_flag = True
    
    def _check_inactivity(self):
        """Check for inactivity and trigger elevator pitch if needed"""
        # Only check if elevator pitch is enabled and we're not already in the middle of a pitch
        if not self.config.ELEVATOR_PITCH_ENABLED or self.inactivity_timer_active:
            return
            
        # Check if inactivity timeout is set
        if hasattr(self.config, 'INACTIVITY_TIMEOUT') and self.config.INACTIVITY_TIMEOUT > 0:
            current_time = time.time()
            elapsed_time = current_time - self.last_interaction_time
            
            # If inactive for the specified timeout, trigger elevator pitch
            if elapsed_time >= self.config.INACTIVITY_TIMEOUT:
                logging.info(f"Inactivity detected for {elapsed_time:.1f} seconds, triggering Elevator Pitch Mode")
                self.inactivity_timer_active = True
                self.run_elevator_pitch()
                # Reset the timer after pitch completes
                self.last_interaction_time = time.time()
                self.inactivity_timer_active = False
    
    def _run_test_mode(self):
        """Run in test mode with mock interactions"""
        try:
            logging.info("Running in test mode")
            
            # Generate mock transcriptions and responses
            for _ in range(5):
                if self.stop_flag:
                    break
                    
                # Get mock transcription
                transcription = self._get_mock_transcription()
                logging.info(f"Mock transcription: {transcription}")
                
                # Process transcription
                self._process_transcription(transcription)
                
                # Wait between interactions
                time.sleep(5)
                
            logging.info("Test mode completed")
            
        except Exception as e:
            logging.error(f"Error in test mode: {str(e)}")
            self.stop_flag = True
    
    def start(self):
        """Start the AI Presenter"""
        try:
            logging.info("Starting AI Presenter")
            
            # Start keyboard listener
            self._start_keyboard_listener()
            
            # Run in test mode or normal mode
            if self.test_mode:
                self._run_test_mode()
            else:
                self._process_audio()
                
        except Exception as e:
            logging.error(f"Error starting AI Presenter: {str(e)}")
        finally:
            # Clean up
            self._cleanup()
    
    def _cleanup(self):
        """Clean up resources"""
        try:
            # Clean up TTS
            if hasattr(self, 'tts'):
                self.tts.cleanup()
            
            # Save context
            self._save_context()
            
            logging.info("AI Presenter cleaned up")
            
        except Exception as e:
            logging.error(f"Error cleaning up AI Presenter: {str(e)}")
    
    def run_elevator_pitch(self):
        """Run the elevator pitch mode
        
        This mode provides a structured, timed demonstration of the AI's capabilities
        in a controlled and engaging manner. The pitch consists of 4 steps:
        1. Introduction (10-15 seconds): Jemma introduces herself and her purpose
        2. Context awareness (20-30 seconds): Demonstrates awareness of the current slide and presentation content
        3. Adaptive learning and control (15-20 seconds): Explains how users can control the AI's behavior
        4. Wrap-up and call to action (10 seconds): Concludes with a summary and invitation to engage
        
        The elevator pitch can be activated in three ways:
        - Voice command: "run elevator pitch mode" or "elevator pitch"
        - Keyboard shortcut: Ctrl+P (configurable in config.json)
        - Inactivity timer: Automatically triggers after a period of inactivity (configurable)
        
        The pitch is designed to keep the total presentation within 60-90 seconds for maximum engagement.
        During the pitch, normal response processing is temporarily muted.
        """
        # Check if elevator pitch mode is enabled
        if not self.config.ELEVATOR_PITCH_ENABLED:
            logging.info("Elevator Pitch Mode is disabled in configuration")
            return
            
        logging.info("Starting Elevator Pitch Mode")
        
        try:
            # Temporarily mute normal responses
            original_mute_state = self.muted
            self.muted = True
            
            # Set a timeout for the entire pitch
            start_time = time.time()
            max_duration = self.config.ELEVATOR_PITCH_TIMEOUT
            
            # Step 1: Introduction (10-15 seconds)
            introduction = (
                "Hello! I'm Jemma Simmons, an AI co-presenter specializing in nutrigenomics and personalized nutrition. "
                "I'm designed to work alongside human presenters, providing expert knowledge and support during presentations. "
                "Let me show you what I can do in this brief demonstration."
            )
            self._play_response(introduction)
            
            # Step 2: Context awareness (20-30 seconds)
            current_slide = self.presentation_context.get_current_context()
            
            # Convert keywords set to list for indexing
            keywords_list = list(current_slide.keywords) if hasattr(current_slide, 'keywords') and current_slide.keywords else ['nutrigenomics']
            
            context_awareness = (
                f"I'm currently aware that we're on slide {self.current_slide_index + 1} of {len(self.slides)}, "
                f"titled '{current_slide.title if hasattr(current_slide, 'title') else 'current slide'}'. "
                f"This slide covers: {', '.join(current_slide.bullet_points[:2] if hasattr(current_slide, 'bullet_points') and len(current_slide.bullet_points) >= 2 else ['key concepts'])}... "
                f"I can respond to questions about this content or any related nutrition topics. "
                f"For example, if you asked me about {keywords_list[0] if keywords_list else 'nutrigenomics'}, "
                f"I could provide detailed information while maintaining a conversational tone. "
                f"I'm also aware of the overall presentation flow and can reference earlier or upcoming slides when relevant."
            )
            self._play_response(context_awareness)
            
            # Step 3: Adaptive learning and control (15-20 seconds)
            adaptive_learning = (
                "You have complete control over my participation. I can be muted with a simple 'be quiet' command or by pressing 'm'. "
                "I respond to natural language instructions like 'next slide' or 'go back'. "
                "If I'm speaking too much, you can interrupt me, and I'll adapt my responses to be more concise. "
                "I'm designed to enhance your presentation, not dominate it."
            )
            self._play_response(adaptive_learning)
            
            # Step 4: Wrap-up and call to action (10 seconds)
            wrap_up = (
                "That's a quick overview of how I can assist with your nutrition presentations. "
                "I'm ready to help answer audience questions, provide additional context, or explain complex concepts. "
                "Just speak naturally, and I'll be your knowledgeable co-presenter throughout this session."
            )
            self._play_response(wrap_up)
            
            # Check if the pitch has timed out
            if time.time() - start_time > max_duration:
                logging.info("Elevator Pitch Mode timed out")
            
            # Restore original mute state
            self.muted = original_mute_state
            
            logging.info("Elevator Pitch Mode completed")
            
        except Exception as e:
            logging.error(f"Error in Elevator Pitch Mode: {str(e)}")
            self.muted = original_mute_state


class ResponseGenerator:
    """Generates contextual responses based on presentation content"""
    
    def __init__(self, config: Config, context: PresentationContext):
        """Initialize the response generator
        
        Args:
            config: Configuration object
            context: Presentation context
        """
        self.config = config
        self.context = context
        self.last_responses = set()  # Track recent responses to avoid repetition
        self.gpt_brain = GPTBrain()
        
        # Initialize context dictionary with default values
        self.context_dict = {}
        current_context = self.context.get_current_context()
        if current_context:
            self.context_dict = {
                "content": current_context.title if hasattr(current_context, 'title') else "",
                "key_points": current_context.bullet_points if hasattr(current_context, 'bullet_points') else [],
                "related_topics": list(current_context.keywords) if hasattr(current_context, 'keywords') else []
            }
    
    def generate_response(self, transcript: str):
        """Generate appropriate response based on transcript and context
        
        Args:
            transcript: Transcribed text
            
        Returns:
            str: Generated response
        """
        current_context = self.context.get_current_context()
        
        # Check for knowledge gaps
        knowledge_gap = self._check_knowledge_gaps(transcript, current_context)
        if knowledge_gap:
            return knowledge_gap
        
        # Check for keyword triggers
        keyword_response = self._check_keyword_triggers(transcript, current_context)
        if keyword_response:
            return keyword_response
        
        # Generate example
        example = self._generate_example(transcript, current_context)
        if example:
            return example
        
        # Default: generate response using GPT
        try:
            response = self.gpt_brain.generate_response(
                transcript, 
                {
                    "slide_title": current_context.title,
                    "bullet_points": current_context.bullet_points,
                    "keywords": list(current_context.keywords)
                }
            )
            
            # Track response to avoid repetition
            self.last_responses.add(response)
            
            return response
        except Exception as e:
            logging.error(f"Error generating response: {str(e)}")
            return "I'm sorry, I couldn't generate a response at the moment."
    
    def _check_knowledge_gaps(self, transcript: str, context: SlideContext):
        """Identify and fill knowledge gaps
        
        Args:
            transcript: Transcribed text
            context: Current slide context
            
        Returns:
            str: Response addressing knowledge gap, or None
        """
        # Simple implementation: check if transcript contains a question
        if "?" in transcript:
            try:
                response = self.gpt_brain.generate_response(
                    transcript,
                    {
                        "slide_title": context.title,
                        "bullet_points": context.bullet_points,
                        "keywords": list(context.keywords)
                    }
                )
                return response
            except Exception as e:
                logging.error(f"Error generating knowledge gap response: {str(e)}")
        
        return None
    
    def _check_keyword_triggers(self, transcript: str, context: SlideContext):
        """Check for keyword triggers from slides
        
        Args:
            transcript: Transcribed text
            context: Current slide context
            
        Returns:
            str: Response based on keyword trigger, or None
        """
        # Check if any keywords from the slide are mentioned in the transcript
        for keyword in context.keywords:
            if keyword.lower() in transcript.lower():
                try:
                    response = self.gpt_brain.generate_response(
                        f"Tell me about {keyword} in the context of {context.title}",
                        {
                            "slide_title": context.title,
                            "bullet_points": context.bullet_points
                        }
                    )
                    return response
                except Exception as e:
                    logging.error(f"Error generating keyword response: {str(e)}")
                    break
        
        return None
    
    def _generate_example(self, transcript: str, context: SlideContext):
        """Generate relevant examples based on context
        
        Args:
            transcript: Transcribed text
            context: Current slide context
            
        Returns:
            str: Example response, or None
        """
        # Check if transcript is asking for an example
        example_triggers = ["example", "instance", "case", "illustration"]
        
        for trigger in example_triggers:
            if trigger in transcript.lower():
                try:
                    response = self.gpt_brain.generate_response(
                        f"Give an example of {context.title}",
                        {
                            "slide_title": context.title,
                            "bullet_points": context.bullet_points
                        }
                    )
                    return self.config.RESPONSE_TEMPLATES["example"].format(example=response)
                except Exception as e:
                    logging.error(f"Error generating example: {str(e)}")
                    break
        
        return None
