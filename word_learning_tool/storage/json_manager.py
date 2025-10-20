"""JSON file storage manager."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from ..config.settings import settings


class JSONManager:
    """Manager for JSON file storage."""

    def __init__(self):
        """Initialize the JSON manager."""
        self.output_dir = settings.output_dir

    def _generate_filename(self, theme: str) -> str:
        """Generate a unique filename for the session."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        theme_safe = theme.replace(' ', '_').replace('/', '_').lower()
        return f"theme_{theme_safe}_{timestamp}.json"

    def save_session(self, theme: str, groups: List[Dict[str, Any]]) -> str:
        """Save a learning session to JSON file."""
        session_data = {
            "session_id": str(uuid.uuid4()),
            "theme": theme,
            "created_at": datetime.now().isoformat(),
            "total_words": sum(len(group.get('words', [])) for group in groups),
            "groups": groups
        }

        filename = self._generate_filename(theme)
        filepath = self.output_dir / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

        return str(filepath)

    def load_session(self, filepath: str) -> Optional[Dict[str, Any]]:
        """Load a learning session from JSON file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading file {filepath}: {e}")
            return None

    def list_sessions(self, theme: Optional[str] = None) -> List[str]:
        """List all saved session files."""
        if not self.output_dir.exists():
            return []

        files = []
        for file_path in self.output_dir.glob("*.json"):
            if theme:
                # Simple theme matching
                if theme.lower() in file_path.stem.lower():
                    files.append(str(file_path))
            else:
                files.append(str(file_path))

        return sorted(files, reverse=True)  # Most recent first