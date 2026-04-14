#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
GPT Brain module for the Jemma Simmons AI Presenter
"""

import os
import logging
import subprocess
import openai
import random

class AIBrain:
    """Main AI Brain interface for the Jemma Simmons AI Presenter"""
    
    def __init__(self, config):
        """Initialize the AI Brain
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.gpt_brain = GPTBrain(test_mode=config.TEST_MODE)
    
    def generate_response(self, query, context=None):
        """Generate a response to a query
        
        Args:
            query (str): The query to respond to
            context (dict, optional): Context information. Defaults to None.
        
        Returns:
            str: The generated response
        """
        return self.gpt_brain.generate_response(query, context)
    
    def generate_summary(self, content):
        """Generate a summary of content
        
        Args:
            content (str): Content to summarize
            
        Returns:
            str: Generated summary
        """
        return self.gpt_brain.generate_summary(content)

class GPTBrain:
    """Handles interaction with GPT-4 for generating contextual responses"""
    
    def __init__(self, test_mode=False):
        """Initialize the GPT Brain
        
        Args:
            test_mode (bool, optional): Whether to run in test mode. Defaults to False.
        """
        self.test_mode = test_mode
        
        if not test_mode:
            try:
                # Try to get API key from environment variable
                self.api_key = os.getenv("OPENAI_API_KEY")
                
                # If not found, try to get from system environment
                if not self.api_key:
                    try:
                        # Run PowerShell command to get user environment variable
                        cmd = "[System.Environment]::GetEnvironmentVariable('OPENAI_API_KEY', 'User')"
                        result = subprocess.run(
                            ["powershell", "-Command", cmd], 
                            capture_output=True, 
                            text=True
                        )
                        if result.returncode == 0:
                            self.api_key = result.stdout.strip()
                            if self.api_key:
                                logging.info("Found API key in user environment variables")
                                # Set it in the current process environment
                                os.environ["OPENAI_API_KEY"] = self.api_key
                    except Exception as e:
                        logging.warning(f"Error getting API key from system environment: {str(e)}")
                
                if not self.api_key:
                    logging.error("OPENAI_API_KEY not found in any environment variables")
                    raise ValueError("OPENAI_API_KEY not found in any environment variables")
                
                # Clean up the API key (remove whitespace, quotes, etc.)
                self.api_key = self.api_key.strip().strip("'\"")
                
                # Log the first few characters of the API key for debugging
                if self.api_key:
                    prefix = self.api_key[:4] + "..." if len(self.api_key) > 4 else ""
                    logging.info(f"Initializing OpenAI client with API key prefix: {prefix}")
                
                # Initialize the OpenAI client with the API key
                try:
                    # Use the API key directly without any modifications
                    self.client = openai.OpenAI(api_key=self.api_key)
                    self._test_connection()
                    logging.info("OpenAI client initialized successfully")
                except Exception as e:
                    logging.error(f"Failed to initialize OpenAI client: {str(e)}")
                    raise ValueError(f"Failed to initialize OpenAI client. Please check your API key.")
                
            except Exception as e:
                logging.error(f"Error initializing OpenAI client: {str(e)}")
                raise ValueError(f"Failed to initialize OpenAI client. Check your API key.")
        else:
            logging.info("Test mode: Using mock GPT Brain")
            self.client = None
    
    def _test_connection(self):
        """Test the connection to the OpenAI API"""
        try:
            # Make a simple API call to test the connection
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": "Hello, are you working?"}
                ],
                max_tokens=5
            )
            logging.info("OpenAI API connection test successful")
        except Exception as e:
            logging.error(f"OpenAI API connection test failed: {str(e)}")
            raise
    
    def generate_response(self, query, context=None):
        """Generate a response to a query
        
        Args:
            query (str): The query to respond to
            context (dict, optional): Context information. Defaults to None.
        
        Returns:
            str: The generated response
        """
        if self.test_mode:
            return self._generate_mock_response(query, context)
            
        try:
            # Prepare system prompt
            system_prompt = (
                "You are Jemma Simmons, an AI co-presenter specializing in nutrigenomics. "
                "You have a British accent and speak in a friendly, engaging manner. "
                "Keep your responses concise, informative, and directly relevant to the question. "
                "Avoid unnecessary introductions or conclusions."
            )
            
            # Add context if available
            if context:
                system_prompt += f"\n\nCurrent slide information: {context}"
            
            # Generate response using OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                temperature=0.7,
                max_tokens=300
            )
            
            # Extract and return the response text
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logging.error(f"Error generating response: {str(e)}")
            return "I'm sorry, I couldn't generate a response at the moment. Let's move on to the next question."
    
    def _generate_mock_response(self, query, context):
        """Generate a mock response for testing
        
        Args:
            query (str): The query to respond to
            context (dict, optional): Context information. Defaults to None.
        
        Returns:
            str: The generated mock response
        """
        # Dictionary of canned responses for common queries
        responses = {
            "what is nutrigenomics": "Nutrigenomics is the study of how foods affect our genes and how our genes affect our response to foods. It's a fascinating field that combines nutrition and genetics.",
            
            "how does this relate to personalized nutrition": "Nutrigenomics is the foundation of personalized nutrition. By understanding your genetic profile, we can tailor dietary recommendations specifically for you, optimizing your health outcomes based on your unique genetic makeup.",
            
            "what are some practical applications": "Practical applications of nutrigenomics include personalized diet plans, targeted supplementation strategies, and prevention of chronic diseases through early intervention based on genetic risk factors.",
            
            "is there evidence to support these claims": "Yes, there is a growing body of evidence supporting the use of nutrigenomics in personalized nutrition. Studies have shown that genetic variations can affect how we respond to different nutrients and diets.",
            
            "next slide please": "Moving to the next slide. This slide covers key gene-diet interactions that have been well-studied in nutrigenomics research.",
            
            "go back to the previous slide": "Going back to the previous slide. This slide provides an introduction to the concept of nutrigenomics and its potential impact on nutrition science.",
            
            "can you summarize this presentation": "This presentation covers the basics of nutrigenomics, including how genes affect nutrition, the importance of personalized nutrition, and the potential impact on health outcomes.",
            
            "thank you for the information": "You're welcome! I'm happy to provide information about nutrigenomics. If you have any more questions about how genes and nutrition interact, feel free to ask.",
            
            "can you explain more about gene-diet interactions": "Gene-diet interactions occur when the effect of a dietary component on a health outcome depends on a person's genetic makeup. For example, some people with certain genetic variants may metabolize caffeine slowly, making them more sensitive to its effects."
        }
        
        # Look for the query in the responses dictionary
        for key, response in responses.items():
            if key.lower() in query.lower():
                return response
        
        # Default responses if no match is found
        default_responses = [
            "That's an interesting question about nutrigenomics. The field is constantly evolving with new research.",
            "Great question! Nutrigenomics helps us understand how our genetic makeup influences our response to different foods and nutrients.",
            "From a nutrigenomics perspective, this is an area where personalized nutrition can make a significant difference.",
            "The research in this area suggests that genetic variations can significantly impact how we process different nutrients."
        ]
        
        return random.choice(default_responses)
        
    def generate_summary(self, content):
        """Generate a summary of content
        
        Args:
            content (str): Content to summarize
            
        Returns:
            str: Generated summary
        """
        if self.test_mode:
            return "This slide covers the basics of nutrigenomics and its applications in personalized nutrition."
            
        try:
            # Generate summary using OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that creates concise summaries."},
                    {"role": "user", "content": f"Please summarize the following content in one sentence:\n\n{content}"}
                ],
                temperature=0.5,
                max_tokens=100
            )
            
            # Extract and return the summary
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logging.error(f"Error generating summary: {str(e)}")
            return "Summary not available."
