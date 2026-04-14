"""
Jemma Simmons AI Presenter Package
"""

from .config import Config
from .presentation import PresentationContext, SlideContext
from .brain import GPTBrain
from .speech import SpeechProcessor
from .tts import TextToSpeech
from .presenter import AIPresenter

__version__ = "1.0.0"
