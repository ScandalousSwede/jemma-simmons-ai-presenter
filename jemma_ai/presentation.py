#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Presentation context module for the Jemma Simmons AI Presenter
"""

import os
import json
import logging
from typing import List, Dict, Set
from dataclasses import dataclass
from pptx import Presentation

@dataclass
class SlideContext:
    """Data class for storing slide information"""
    title: str
    bullet_points: List[str]
    speaker_notes: str
    keywords: Set[str]

class PresentationContext:
    """Manages presentation context and slide information"""
    
    def __init__(self, config):
        """Initialize presentation context
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.slides: List[SlideContext] = []
        self.current_slide = 0
        self.knowledge_base = self._load_knowledge_base()
        self._load_presentation()

    def _load_presentation(self):
        """Load and parse PowerPoint presentation"""
        try:
            prs = Presentation(self.config.PRESENTATION_FILE)
            for slide in prs.slides:
                bullet_points = []
                speaker_notes = ""
                keywords = set()
                
                # Extract slide title
                title = ""
                if hasattr(slide.shapes, "title") and slide.shapes.title:
                    title = slide.shapes.title.text
                
                # Extract bullet points and other text
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        if not (hasattr(slide.shapes, "title") and shape == slide.shapes.title):  # Skip title (already captured)
                            bullet_points.append(shape.text)
                
                # Extract speaker notes if available
                # Note: comments attribute might not exist in all PowerPoint files
                if hasattr(slide, "comments") and slide.comments:
                    for comment in slide.comments:
                        speaker_notes += comment.text + "\n"
                
                # Extract keywords (simple implementation)
                for point in bullet_points:
                    for word in point.split():
                        if len(word) > 4 and word.lower() not in {"about", "these", "those", "their", "there"}:
                            keywords.add(word.lower())
                
                # Create slide context
                self.slides.append(SlideContext(title, bullet_points, speaker_notes, keywords))
            
            logging.info(f"Loaded {len(self.slides)} slides from presentation")
        except Exception as e:
            logging.error(f"Error loading presentation: {e}")
            # Ensure at least one slide exists even if loading fails
            if not self.slides:
                self.slides.append(SlideContext("Fallback Slide", ["Error loading presentation"], "", set()))

    def _load_knowledge_base(self):
        """Load supplementary knowledge base for enhanced responses"""
        knowledge_base = {}
        kb_file = "knowledge_base.json"
        
        if os.path.exists(kb_file):
            try:
                with open(kb_file, "r") as f:
                    knowledge_base = json.load(f)
                logging.info(f"Loaded knowledge base from {kb_file}")
            except Exception as e:
                logging.error(f"Error loading knowledge base: {e}")
        
        return knowledge_base

    def get_current_context(self):
        """Get context for current slide"""
        if not self.slides:
            return SlideContext("No Slides", [], "", set())
        return self.slides[self.current_slide]

    def advance_slide(self):
        """Move to next slide"""
        if self.slides and self.current_slide < len(self.slides) - 1:
            self.current_slide += 1
            return True
        return False

    def previous_slide(self):
        """Move to previous slide"""
        if self.slides and self.current_slide > 0:
            self.current_slide -= 1
            return True
        return False
