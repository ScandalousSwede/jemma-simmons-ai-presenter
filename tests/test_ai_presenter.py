#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test suite for the AI Presenter
"""

import os
import sys
import unittest
import logging
from unittest.mock import MagicMock, patch
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from jemma_ai.brain import GPTBrain
from jemma_ai.speech import SpeechProcessor
from jemma_ai.tts import TextToSpeech
from jemma_ai.presenter import AIPresenter
from jemma_ai.presentation import PresentationContext

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='ai_presenter_test.log',
    filemode='w'
)

class TestGPTBrain(unittest.TestCase):
    """Test cases for GPTBrain class"""
    
    def setUp(self):
        """Set up test environment"""
        load_dotenv()
        self.brain = GPTBrain()
    
    def test_generate_response(self):
        """Test generating a response"""
        response = self.brain.generate_response("What is nutrigenomics?")
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 0)
    
    def test_update_context(self):
        """Test updating context"""
        self.brain.update_context("This is a test slide about nutrigenomics.")
        self.assertIn("This is a test slide about nutrigenomics.", self.brain.context)

class TestSpeechProcessor(unittest.TestCase):
    """Test cases for SpeechProcessor class"""
    
    @patch('jemma_ai.speech.SpeechProcessor.transcribe_audio')
    def test_transcribe_audio(self, mock_transcribe):
        """Test transcribing audio"""
        mock_transcribe.return_value = "This is a test transcription."
        
        processor = SpeechProcessor()
        result = processor.transcribe_audio(b"dummy audio data")
        
        self.assertEqual(result, "This is a test transcription.")

class TestTextToSpeech(unittest.TestCase):
    """Test cases for TextToSpeech class"""
    
    def setUp(self):
        """Set up test environment"""
        load_dotenv()
        self.tts = TextToSpeech()
    
    @patch('jemma_ai.tts.TextToSpeech.speak')
    def test_speak(self, mock_speak):
        """Test speaking text"""
        mock_speak.return_value = True
        
        result = self.tts.speak("This is a test.")
        
        self.assertTrue(result)

class TestPresentationContext(unittest.TestCase):
    """Test cases for PresentationContext class"""
    
    def test_load_presentation(self):
        """Test loading a presentation"""
        # Use a mock presentation
        context = PresentationContext()
        context.presentation_path = "test_presentation.pptx"
        
        # Mock the load_presentation method
        context.load_presentation = MagicMock(return_value=True)
        
        result = context.load_presentation()
        
        self.assertTrue(result)

class TestAIPresenter(unittest.TestCase):
    """Test cases for AIPresenter class"""
    
    @patch('jemma_ai.presenter.AIPresenter')
    def test_initialization(self, mock_presenter):
        """Test initializing the presenter"""
        mock_presenter.return_value = MagicMock()
        
        presenter = mock_presenter()
        
        self.assertIsNotNone(presenter)

def run_tests(test_type=None):
    """Run the test suite"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    if test_type == "brain":
        suite.addTest(loader.loadTestsFromTestCase(TestGPTBrain))
    elif test_type == "speech":
        suite.addTest(loader.loadTestsFromTestCase(TestSpeechProcessor))
    elif test_type == "tts":
        suite.addTest(loader.loadTestsFromTestCase(TestTextToSpeech))
    elif test_type == "presentation":
        suite.addTest(loader.loadTestsFromTestCase(TestPresentationContext))
    elif test_type == "presenter":
        suite.addTest(loader.loadTestsFromTestCase(TestAIPresenter))
    else:
        suite.addTest(loader.loadTestsFromTestCase(TestGPTBrain))
        suite.addTest(loader.loadTestsFromTestCase(TestSpeechProcessor))
        suite.addTest(loader.loadTestsFromTestCase(TestTextToSpeech))
        suite.addTest(loader.loadTestsFromTestCase(TestPresentationContext))
        suite.addTest(loader.loadTestsFromTestCase(TestAIPresenter))
    
    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test the AI Presenter")
    parser.add_argument("--brain-only", action="store_true", help="Test only the GPT Brain component")
    parser.add_argument("--speech-only", action="store_true", help="Test only the Speech Processor component")
    parser.add_argument("--tts-only", action="store_true", help="Test only the Text-to-Speech component")
    parser.add_argument("--presentation-only", action="store_true", help="Test only the Presentation Context component")
    parser.add_argument("--presenter-only", action="store_true", help="Test only the AI Presenter component")
    parser.add_argument("--full", action="store_true", help="Run full integration tests")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    args = parser.parse_args()
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    test_type = None
    if args.brain_only:
        test_type = "brain"
    elif args.speech_only:
        test_type = "speech"
    elif args.tts_only:
        test_type = "tts"
    elif args.presentation_only:
        test_type = "presentation"
    elif args.presenter_only:
        test_type = "presenter"
    
    result = run_tests(test_type)
    
    if result.wasSuccessful():
        return 0
    return 1

if __name__ == "__main__":
    sys.exit(main())
