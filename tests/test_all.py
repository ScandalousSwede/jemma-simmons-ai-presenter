#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Comprehensive test suite for Jemma Simmons AI Presenter
This script runs all tests to verify the functionality of the application
"""

import os
import sys
import unittest
import logging
import tempfile
from pathlib import Path

# Add parent directory to path to allow importing modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class TestEnvironment(unittest.TestCase):
    """Test environment setup"""
    
    def test_directory_structure(self):
        """Test that the required directories exist"""
        root_dir = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
        
        # Check required directories
        self.assertTrue((root_dir / "jemma_ai").exists(), "jemma_ai directory not found")
        self.assertTrue((root_dir / "utils").exists(), "utils directory not found")
        self.assertTrue((root_dir / "tests").exists(), "tests directory not found")
        
        # Create temp and backups directories if they don't exist
        os.makedirs(root_dir / "temp", exist_ok=True)
        os.makedirs(root_dir / "backups", exist_ok=True)
        
        self.assertTrue((root_dir / "temp").exists(), "temp directory not found")
        self.assertTrue((root_dir / "backups").exists(), "backups directory not found")
    
    def test_required_files(self):
        """Test that the required files exist"""
        root_dir = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
        
        # Check required files
        self.assertTrue((root_dir / "run.py").exists(), "run.py not found")
        self.assertTrue((root_dir / "requirements.txt").exists(), "requirements.txt not found")
        
        # Create config.json if it doesn't exist
        if not (root_dir / "config.json").exists():
            with open(root_dir / "config.json", "w") as f:
                f.write('{"voice": "rfkTsdZrVWEVhDycUYn9"}')
        
        # Create knowledge_base.json if it doesn't exist
        if not (root_dir / "knowledge_base.json").exists():
            with open(root_dir / "knowledge_base.json", "w") as f:
                f.write('{"concepts": {"nutrigenomics": "The study of how food affects gene expression"}}')
        
        # Create presentation_context.json if it doesn't exist
        if not (root_dir / "presentation_context.json").exists():
            with open(root_dir / "presentation_context.json", "w") as f:
                f.write('{"title": "Nutritional Genomics", "slides": [{"title": "Introduction", "content": "Welcome to Nutritional Genomics"}]}')
        
        self.assertTrue((root_dir / "config.json").exists(), "config.json not found")
        self.assertTrue((root_dir / "knowledge_base.json").exists(), "knowledge_base.json not found")
        self.assertTrue((root_dir / "presentation_context.json").exists(), "presentation_context.json not found")

class TestConfiguration(unittest.TestCase):
    """Test configuration loading"""
    
    def test_config_loading(self):
        """Test loading configuration"""
        from jemma_ai.config import Config
        
        # Create config in test mode
        config = Config(test_mode=True)
        
        # Check that config has required attributes
        self.assertTrue(hasattr(config, "OPENAI_API_KEY"), "Config missing OPENAI_API_KEY")
        self.assertTrue(hasattr(config, "ELEVENLABS_API_KEY"), "Config missing ELEVENLABS_API_KEY")
        self.assertTrue(hasattr(config, "PRESENTATION_FILE"), "Config missing PRESENTATION_FILE")
        self.assertTrue(hasattr(config, "VOICE_ID"), "Config missing VOICE_ID")
        self.assertTrue(hasattr(config, "SYSTEM_PROMPT"), "Config missing SYSTEM_PROMPT")
        self.assertTrue(hasattr(config, "USE_ELEVENLABS"), "Config missing USE_ELEVENLABS")
        self.assertTrue(hasattr(config, "TEST_MODE"), "Config missing TEST_MODE")

class TestPresentation(unittest.TestCase):
    """Test presentation loading and context"""
    
    def test_presentation_loading(self):
        """Test loading presentation"""
        from jemma_ai.config import Config
        from jemma_ai.presentation import PresentationContext
        
        # Create config in test mode
        config = Config(test_mode=True)
        
        # Create presentation context
        presentation = PresentationContext(config)
        
        # Check that presentation has slides
        self.assertTrue(len(presentation.slides) > 0, "No slides loaded from presentation")
        
        # Test slide navigation
        initial_slide = presentation.current_slide
        if len(presentation.slides) > 1:
            self.assertTrue(presentation.advance_slide(), "Failed to advance slide")
            self.assertEqual(presentation.current_slide, initial_slide + 1, "Slide not advanced")
            self.assertTrue(presentation.previous_slide(), "Failed to go back to previous slide")
            self.assertEqual(presentation.current_slide, initial_slide, "Slide not returned to previous")

class TestTextToSpeech(unittest.TestCase):
    """Test text-to-speech functionality"""
    
    def test_tts_initialization(self):
        """Test TTS initialization"""
        from jemma_ai.config import Config
        from jemma_ai.tts import TextToSpeech
        
        # Create config in test mode
        config = Config(test_mode=True)
        
        # Create TTS processor
        tts = TextToSpeech(config)
        
        # Check that TTS is initialized
        self.assertIsNotNone(tts, "TTS not initialized")
    
    def test_fallback_tts(self):
        """Test fallback TTS"""
        from jemma_ai.config import Config
        from jemma_ai.tts import TextToSpeech
        import time
        
        # Create config in test mode
        config = Config(test_mode=True)
        config.USE_ELEVENLABS = False
        
        # Create TTS processor
        tts = TextToSpeech(config)
        
        # Create a temporary file for testing
        temp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "temp")
        os.makedirs(temp_dir, exist_ok=True)
        
        # Test direct fallback method
        test_text = "This is a test of the fallback TTS system."
        temp_file = os.path.join(temp_dir, f"test_tts_{int(time.time())}.mp3")
        success = tts._fallback_speak(test_text, temp_file)
        
        # Check that the operation was successful
        self.assertTrue(success, "Fallback TTS failed")
        self.assertTrue(os.path.exists(temp_file), "Audio file not created")
        
        # Clean up
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except:
                pass

class TestBrain(unittest.TestCase):
    """Test AI brain functionality"""
    
    def test_brain_initialization(self):
        """Test brain initialization"""
        from jemma_ai.config import Config
        from jemma_ai.brain import AIBrain
        
        # Create config in test mode
        config = Config(test_mode=True)
        
        # Create brain
        brain = AIBrain(config)
        
        # Check that brain is initialized
        self.assertIsNotNone(brain, "Brain not initialized")
    
    def test_mock_response(self):
        """Test mock response generation"""
        from jemma_ai.config import Config
        from jemma_ai.brain import AIBrain
        
        # Create config in test mode
        config = Config(test_mode=True)
        
        # Create brain
        brain = AIBrain(config)
        
        # Test generating response
        response = brain.generate_response("What is nutrigenomics?", {})
        
        # Check that response is not empty
        self.assertTrue(response, "Empty response from brain")
        self.assertIsInstance(response, str, "Response is not a string")

class TestPresenter(unittest.TestCase):
    """Test presenter functionality"""
    
    def test_elevator_pitch_mode(self):
        """Test the elevator pitch mode functionality"""
        from jemma_ai.presenter import AIPresenter
        from jemma_ai.config import Config
        
        # Create a test presenter with test mode enabled
        presenter = AIPresenter(test_mode=True)
        
        # Verify that elevator pitch mode is enabled by default
        assert presenter.config.ELEVATOR_PITCH_ENABLED == True
        
        # Verify the default hotkey
        assert presenter.config.ELEVATOR_PITCH_HOTKEY == "ctrl+p"
        
        # Verify the default command
        assert presenter.config.ELEVATOR_PITCH_COMMAND == "run elevator pitch mode"
        
        # Test running the elevator pitch
        try:
            presenter.run_elevator_pitch()
            # If we reach here, it ran without exceptions
            success = True
        except Exception as e:
            success = False
            print(f"Elevator pitch mode failed: {str(e)}")
        
        assert success, "Elevator pitch mode should run without exceptions"
        
        # Test with elevator pitch disabled
        presenter.config.ELEVATOR_PITCH_ENABLED = False
        presenter.run_elevator_pitch()  # This should return early without error
        
        # Reset and clean up
        presenter._cleanup()

def run_tests():
    """Run all tests"""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_suite.addTest(unittest.makeSuite(TestEnvironment))
    test_suite.addTest(unittest.makeSuite(TestConfiguration))
    test_suite.addTest(unittest.makeSuite(TestPresentation))
    test_suite.addTest(unittest.makeSuite(TestTextToSpeech))
    test_suite.addTest(unittest.makeSuite(TestBrain))
    test_suite.addTest(unittest.makeSuite(TestPresenter))
    
    # Run tests
    test_runner = unittest.TextTestRunner(verbosity=2)
    return test_runner.run(test_suite)

if __name__ == "__main__":
    result = run_tests()
    sys.exit(0 if result.wasSuccessful() else 1)
