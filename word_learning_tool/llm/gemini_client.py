"""Gemini API client for content generation."""

import google.generativeai as genai
import json
import time
from typing import Dict, Any, Optional
from ..config.settings import settings


class GeminiClient:
    """Client for interacting with Gemini API."""

    def __init__(self):
        """Initialize the Gemini client."""
        api_key = settings.gemini_api_key
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")

        genai.configure(api_key=api_key)
        self.api_config = settings.api_config

    def _get_model(self, task_type: str) -> str:
        """Get the appropriate model for a task type."""
        task_mapping = settings.model_for_task
        return task_mapping.get(task_type, 'gemini-2.5-pro')

    def _retry_on_failure(self, func, *args, max_retries: int = None, **kwargs):
        """Retry function call on failure."""
        max_retries = max_retries or self.api_config.get('retry_attempts', 3)
        retry_delay = self.api_config.get('retry_delay', 2)

        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                print(f"Attempt {attempt + 1} failed: {e}. Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)

    def generate_content(self, prompt: str, task_type: str = 'word_card',
                        response_format: str = 'text') -> str:
        """Generate content using Gemini API."""
        model_name = self._get_model(task_type)
        model_config = settings.model_config(model_name)

        # Create model with configuration
        model = genai.GenerativeModel(
            model_name=model_name,
            generation_config={
                'temperature': model_config.get('temperature', 0.7),
                'max_output_tokens': model_config.get('max_tokens', 8192),
            }
        )

        # Generate content with retry
        response = self._retry_on_failure(
            model.generate_content,
            prompt=prompt
        )

        # Return response text
        if response_format == 'json':
            try:
                return json.loads(response.text)
            except json.JSONDecodeError:
                # If response is not valid JSON, return as text
                return response.text
        return response.text

    def generate_json_response(self, prompt: str, task_type: str = 'word_card') -> Dict[str, Any]:
        """Generate content and parse as JSON."""
        response = self.generate_content(prompt, task_type, 'json')
        if isinstance(response, dict):
            return response
        else:
            # Try to parse JSON if not already parsed
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                # Return error structure if parsing fails
                return {
                    'error': 'Failed to parse JSON response',
                    'raw_response': response
                }