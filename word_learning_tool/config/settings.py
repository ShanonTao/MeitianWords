"""Configuration management for the word learning tool."""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Settings class to manage configuration."""

    def __init__(self):
        self.config_dir = Path(__file__).parent
        self.root_dir = self.config_dir.parent
        self.data_dir = Path(os.getenv('DATA_DIR', self.root_dir / 'data'))
        self.output_dir = self.data_dir / 'output'

        # Ensure directories exist
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Load model configuration
        self.models_config = self._load_yaml('models.yaml')

    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """Load YAML configuration file."""
        file_path = self.config_dir / filename
        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    @property
    def gemini_api_key(self) -> str:
        """Get Gemini API key from environment."""
        return os.getenv('GEMINI_API_KEY', '')

    @property
    def model_for_task(self) -> Dict[str, str]:
        """Get task to model mapping."""
        return self.models_config.get('task_mapping', {})

    @property
    def model_config(self, model_name: str) -> Dict[str, Any]:
        """Get configuration for a specific model."""
        return self.models_config.get('models', {}).get(model_name, {})

    @property
    def api_config(self) -> Dict[str, Any]:
        """Get API configuration."""
        return self.models_config.get('api', {})

# Global settings instance
settings = Settings()