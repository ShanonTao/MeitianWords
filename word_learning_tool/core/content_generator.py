"""Content generation for word cards and challenges."""

import yaml
from pathlib import Path
from typing import Dict, Any, List, Tuple
from ..llm.gemini_client import GeminiClient
from ..config.settings import settings


class ContentGenerator:
    """Generate learning content for word groups."""

    def __init__(self):
        """Initialize the content generator."""
        self.client = GeminiClient()
        self.prompts_dir = Path(__file__).parent.parent / 'prompts'
        self._load_prompts()

    def _load_prompts(self):
        """Load prompt templates."""
        self.prompts = {}
        for prompt_file in ['word_card.yaml', 'challenge_task.yaml']:
            file_path = self.prompts_dir / prompt_file
            with open(file_path, 'r', encoding='utf-8') as f:
                self.prompts[prompt_file.replace('.yaml', '')] = yaml.safe_load(f)

    def generate_word_cards(self, theme: str, group_name: str, words: List[str]) -> List[Dict[str, Any]]:
        """Generate word cards for a group of words."""
        prompt_template = self.prompts['word_card']
        prompt = self._format_prompt(prompt_template, {
            'theme': theme,
            'group_name': group_name,
            'words': ', '.join(words)
        })

        response = self.client.generate_json_response(prompt, task_type='word_card')

        if 'error' in response:
            print(f"Error generating word cards: {response['error']}")
            # Return basic cards
            return self._generate_basic_cards(words)

        return response.get('word_cards', [])

    def generate_challenges(self, theme: str, group_name: str, words: List[str]) -> Dict[str, Any]:
        """Generate challenge tasks for a group of words."""
        prompt_template = self.prompts['challenge_task']
        prompt = self._format_prompt(prompt_template, {
            'theme': theme,
            'group_name': group_name,
            'words': ', '.join(words)
        })

        response = self.client.generate_json_response(prompt, task_type='challenge_task')

        if 'error' in response:
            print(f"Error generating challenges: {response['error']}")
            # Return basic challenges
            return self._generate_basic_challenges(words)

        return response.get('challenges', {})

    def modify_word_card(self, word: str, instruction: str, theme: str) -> Dict[str, Any]:
        """Modify a specific word card based on user instruction."""
        prompt = f"""请根据用户的修改要求，重新生成单词"{word}"的学习卡片。

主题：{theme}
修改要求：{instruction}

请保持原有格式，只修改相关部分。按照之前的JSON格式返回结果。"""

        response = self.client.generate_json_response(prompt, task_type='modify_content')

        if 'error' in response:
            print(f"Error modifying word card: {response['error']}")
            return {}

        return response

    def modify_challenge(self, challenge_type: str, instruction: str, words: List[str]) -> Any:
        """Modify a specific challenge type."""
        prompt = f"""请根据用户的修改要求，重新生成{challenge_type}类型的挑战任务。

相关单词：{', '.join(words)}
修改要求：{instruction}

请保持原有格式，按照之前的JSON格式返回结果。"""

        response = self.client.generate_json_response(prompt, task_type='modify_content')

        if 'error' in response:
            print(f"Error modifying challenge: {response['error']}")
            return {}

        return response

    def _format_prompt(self, prompt_template: Dict[str, Any], variables: Dict[str, str]) -> str:
        """Format prompt template with variables."""
        system_prompt = prompt_template.get('system_prompt', '')
        template = prompt_template.get('template', '')

        # Replace variables in template
        for key, value in variables.items():
            template = template.replace(f'{{{key}}}', value)

        return f"{system_prompt}\n\n{template}"

    def _generate_basic_cards(self, words: List[str]) -> List[Dict[str, Any]]:
        """Generate basic word cards as fallback."""
        cards = []
        for word in words:
            cards.append({
                "word": word,
                "part_of_speech": "n.",
                "pronunciation": f"/{word}/",
                "chinese_meaning": "需要查询",
                "example_sentence": f"This is a {word}.",
                "example_translation": f"这是一个{word}。",
                "drawing_prompt": f"卡通风格，一个关于{word}的简单图案",
                "memory_tips": ["请查询详细释义"]
            })
        return cards

    def _generate_basic_challenges(self, words: List[str]) -> Dict[str, Any]:
        """Generate basic challenges as fallback."""
        return {
            "fill_in_blanks": [{
                "id": "fib_1",
                "content": f"Please fill in the blank: ___",
                "translation": "请填空",
                "blanks": words[:1],
                "covered_words": words[:1]
            }],
            "word_matching": [],
            "story_time": [],
            "sentence_scramble": [],
            "guess_word": []
        }