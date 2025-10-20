"""Word processing and grouping logic."""

import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
from ..llm.gemini_client import GeminiClient


class WordProcessor:
    """Processor for word list and grouping."""

    def __init__(self):
        """Initialize the word processor."""
        self.client = GeminiClient()

    def parse_input(self, input_str: str) -> List[str]:
        """Parse word input string supporting multiple separators."""
        # Split by spaces, commas, or semicolons
        words = re.split(r'[\s,;]+', input_str.strip())
        # Filter empty strings and validate
        words = [w.strip() for w in words if w.strip()]
        # Validate words (only letters allowed)
        valid_words = []
        for word in words:
            if re.match(r'^[a-zA-Z]+$', word):
                valid_words.append(word.lower())
            else:
                print(f"Warning: '{word}' is not a valid word (letters only). Skipping.")
        return valid_words

    def load_from_file(self, file_path: str) -> List[str]:
        """Load words from a text file."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if path.suffix.lower() != '.txt':
            raise ValueError("Only .txt files are supported")

        words = []
        with open(path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                word = line.strip()
                if word and re.match(r'^[a-zA-Z]+$', word):
                    words.append(word.lower())
                elif word:
                    print(f"Warning: Line {line_num} contains invalid word: '{word}'. Skipping.")

        return words

    def group_words(self, words: List[str], theme: str) -> List[Dict[str, Any]]:
        """Group words based on theme using AI."""
        if len(words) < 10:
            # If less than 10 words, create single group
            return [{
                "name": f"{theme} - 基础词汇",
                "words": words
            }]

        # Create grouping prompt
        prompt = f"""请将以下单词列表按照主题"{theme}"进行智能分组。

单词列表：{', '.join(words)}

分组要求：
1. 每组7-15个单词（可以适当超出或不足）
2. 基于单词的语义关联性进行分组
3. 为每个分组起一个合适的名称
4. 确保所有单词都被分组

请按照以下JSON格式返回结果：
{{
  "groups": [
    {{
      "name": "分组名称",
      "words": ["word1", "word2", "word3"]
    }},
    {{
      "name": "分组名称2",
      "words": ["word4", "word5", "word6"]
    }}
  ]
}}

重要：必须返回有效的JSON格式。"""

        # Get AI response
        response = self.client.generate_json_response(prompt, task_type='grouping')

        if 'error' in response:
            print(f"Error in grouping: {response['error']}")
            # Fallback to single group
            return [{"name": f"{theme} - 词汇表", "words": words}]

        groups = response.get('groups', [])
        if not groups:
            print("Warning: No groups generated, creating single group")
            return [{"name": f"{theme} - 词汇表", "words": words}]

        # Validate that all words are included
        grouped_words = []
        for group in groups:
            grouped_words.extend(group.get('words', []))

        missing_words = set(words) - set(grouped_words)
        if missing_words:
            print(f"Warning: Some words were not grouped: {missing_words}")
            # Add missing words to first group
            if groups:
                groups[0]['words'].extend(list(missing_words))

        return groups