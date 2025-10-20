# Word Learning Tool 🎯

AI-powered English vocabulary learning material generator for elementary school students (grades 3-6).

## Features

- 🤖 AI-powered word grouping based on semantic similarity
- 📚 Generate complete word cards with pronunciation, examples, and memory tips
- 🎯 Create 5 types of challenge exercises
- 💾 Save content as structured JSON files
- 🎨 Beautiful command-line interface

## Installation

1. Clone the repository
```bash
git clone <repository-url>
cd word_learning_tool
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Set up environment variables
```bash
cp .env.example .env
# Edit .env and add your Gemini API key
```

## Usage

1. Run the program
```bash
python main.py
```

2. Follow the prompts:
   - Enter a theme (e.g., "Space Exploration")
   - Choose input method (direct or file)
   - Input words or provide a .txt file path
   - Confirm AI-generated groups
   - Review and confirm generated content
   - Save results

## Input Formats

### Direct Input
```
sun, moon, star; planet, galaxy, universe
```

### File Input
Create a .txt file with one word per line:
```
sun
moon
star
planet
galaxy
universe
```

## Output Format

The tool saves content as JSON files in the `data/output/` directory:

```json
{
  "session_id": "uuid",
  "theme": "Space Exploration",
  "created_at": "2024-01-20T10:00:00",
  "total_words": 20,
  "groups": [
    {
      "name": "Celestial Bodies",
      "words": ["sun", "moon", "star"],
      "word_cards": [...],
      "challenges": {...}
    }
  ]
}
```

## Requirements

- Python 3.9+
- Gemini API key
- Internet connection

## Project Structure

```
word_learning_tool/
├── main.py              # Entry point
├── config/              # Configuration files
├── core/                # Core logic
├── llm/                 # AI model integration
├── storage/             # Data persistence
├── ui/                  # User interface
├── prompts/             # AI prompt templates
├── data/output/         # Generated content
└── requirements.txt     # Dependencies
```

## License

MIT License