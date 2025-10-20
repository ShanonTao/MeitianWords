"""Command line interface for the word learning tool."""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text

from ..core.word_processor import WordProcessor
from ..core.content_generator import ContentGenerator
from ..storage.json_manager import JSONManager


class WordLearningCLI:
    """Command line interface for the word learning tool."""

    def __init__(self):
        """Initialize the CLI."""
        self.console = Console()
        self.processor = WordProcessor()
        self.generator = ContentGenerator()
        self.storage = JSONManager()

    def run(self):
        """Run the main application."""
        self.show_welcome()

        # Get theme
        theme = self.get_theme()
        if not theme:
            self.console.print("Goodbye!", style="bold blue")
            return

        # Get words
        words = self.get_words()
        if not words:
            self.console.print("No words provided. Goodbye!", style="bold red")
            return

        # Process words
        groups = self.process_words(theme, words)
        if not groups:
            return

        # Generate content
        completed_groups = self.generate_content(theme, groups)
        if not completed_groups:
            return

        # Save results
        self.save_results(theme, completed_groups)

    def show_welcome(self):
        """Show welcome message."""
        welcome_text = """
[bold cyan]🎯 Word Learning Tool[/bold cyan]
[dim]AI-powered English vocabulary learning material generator[/dim]

Generate complete learning materials including:
• Word cards with pronunciation and examples
• 5 types of challenge exercises
• Interactive confirmation process
        """
        self.console.print(Panel(welcome_text, border_style="cyan"))

    def get_theme(self) -> str:
        """Get theme from user input."""
        theme = Prompt.ask(
            "📚 Please enter the theme",
            default="Space Exploration"
        )
        return theme.strip()

    def get_words(self) -> List[str]:
        """Get words from user input or file."""
        choice = Prompt.ask(
            "\n📝 Choose input method",
            choices=["direct", "file"],
            default="direct"
        )

        if choice == "direct":
            input_str = Prompt.ask(
                "\n✏️  Enter words (separated by space, comma, or semicolon)"
            )
            words = self.processor.parse_input(input_str)
        else:
            file_path = Prompt.ask("\n📂 Enter the path to .txt file")
            try:
                words = self.processor.load_from_file(file_path)
            except Exception as e:
                self.console.print(f"❌ Error loading file: {e}", style="red")
                return []

        self.console.print(f"\n✅ Loaded {len(words)} words", style="green")
        if len(words) > 0:
            self.console.print(f"📝 Sample words: {', '.join(words[:5])}...", style="dim")

        return words

    def process_words(self, theme: str, words: List[str]) -> Optional[List[Dict[str, Any]]]:
        """Process and group words."""
        self.console.print("\n🔄 Processing words...", style="yellow")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        ) as progress:
            task = progress.add_task("Grouping words...", total=None)

            try:
                groups = self.processor.group_words(words, theme)
                progress.update(task, completed=True)
            except Exception as e:
                self.console.print(f"❌ Error grouping words: {e}", style="red")
                return None

        # Show grouping results
        self.show_groups(groups)

        # Confirm grouping
        if not Confirm.ask("\n✅ Do you confirm this grouping?", default=True):
            self.console.print("Grouping cancelled.", style="yellow")
            return None

        return groups

    def show_groups(self, groups: List[Dict[str, Any]]):
        """Display grouping results."""
        self.console.print("\n📊 Grouping Results:", style="bold cyan")

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Group", style="cyan", width=30)
        table.add_column("Word Count", justify="center", style="green")
        table.add_column("Sample Words", style="yellow")

        for i, group in enumerate(groups, 1):
            words = group.get('words', [])
            sample = ', '.join(words[:3])
            if len(words) > 3:
                sample += f" ... (+{len(words)-3} more)"

            table.add_row(
                f"{i}. {group.get('name', 'Unknown')}",
                str(len(words)),
                sample
            )

        self.console.print(table)

    def generate_content(self, theme: str, groups: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate content for each group."""
        completed_groups = []

        for i, group in enumerate(groups, 1):
            self.console.print(f"\n📚 Processing Group {i}: {group['name']}", style="bold cyan")
            words = group['words']

            # Generate word cards
            self.console.print("  📄 Generating word cards...", style="yellow")
            word_cards = self.generator.generate_word_cards(theme, group['name'], words)

            if not word_cards:
                self.console.print("  ❌ Failed to generate word cards", style="red")
                continue

            # Show sample word card
            self.show_word_card_sample(word_cards[0])

            if not Confirm.ask("  ✅ Confirm word cards?", default=True):
                if not Confirm.ask("  🔄 Regenerate word cards?", default=False):
                    continue
                word_cards = self.generator.generate_word_cards(theme, group['name'], words)

            # Generate challenges
            self.console.print("  🎯 Generating challenge tasks...", style="yellow")
            challenges = self.generator.generate_challenges(theme, group['name'], words)

            if not challenges:
                self.console.print("  ❌ Failed to generate challenges", style="red")
                continue

            # Show challenge summary
            self.show_challenge_summary(challenges)

            if not Confirm.ask("  ✅ Confirm challenges?", default=True):
                if not Confirm.ask("  🔄 Regenerate challenges?", default=False):
                    continue
                challenges = self.generator.generate_challenges(theme, group['name'], words)

            # Add completed group
            completed_group = {
                "name": group['name'],
                "words": words,
                "word_cards": word_cards,
                "challenges": challenges
            }
            completed_groups.append(completed_group)
            self.console.print(f"  ✅ Group {i} completed!", style="green bold")

        return completed_groups

    def show_word_card_sample(self, card: Dict[str, Any]):
        """Show a sample word card."""
        panel_content = f"""
[bold]Word:[/bold] {card.get('word', 'N/A')}
[bold]Part of Speech:[/bold] {card.get('part_of_speech', 'N/A')}
[bold]Pronunciation:[/bold] {card.get('pronunciation', 'N/A')}
[bold]Meaning:[/bold] {card.get('chinese_meaning', 'N/A')}
[bold]Example:[/bold] {card.get('example_sentence', 'N/A')}
[bold]Drawing Prompt:[/bold] {card.get('drawing_prompt', 'N/A')[:50]}...
        """
        self.console.print(Panel(panel_content.strip(), title="📄 Sample Word Card", border_style="blue"))

    def show_challenge_summary(self, challenges: Dict[str, Any]):
        """Show summary of generated challenges."""
        summary = []
        for task_type, tasks in challenges.items():
            count = len(tasks) if isinstance(tasks, list) else 1
            summary.append(f"  • {task_type.replace('_', ' ').title()}: {count} task(s)")

        self.console.print("\n🎯 Challenge Summary:", style="cyan")
        for line in summary:
            self.console.print(line, style="dim")

    def save_results(self, theme: str, groups: List[Dict[str, Any]]):
        """Save the generated content."""
        self.console.print("\n💾 Saving results...", style="yellow")

        try:
            filepath = self.storage.save_session(theme, groups)
            self.console.print(f"✅ Saved to: {filepath}", style="green bold")
            self.console.print(f"\n🎉 Success! Generated {len(groups)} groups with {sum(len(g['words']) for g in groups)} total words.", style="bold cyan")
        except Exception as e:
            self.console.print(f"❌ Error saving: {e}", style="red")


def main():
    """Main entry point."""
    try:
        cli = WordLearningCLI()
        cli.run()
    except KeyboardInterrupt:
        console = Console()
        console.print("\n\n👋 Goodbye!", style="bold blue")
        sys.exit(0)
    except Exception as e:
        console = Console()
        console.print(f"\n❌ An error occurred: {e}", style="red")
        sys.exit(1)