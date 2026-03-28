# Self-Debate Agents

Two AI agents debate any statement you provide — one argues **FOR**, the other **AGAINST** — over 6 alternating rounds with evidence-based rebuttals.

## Quick Start

```bash
# 1. Install dependencies
pip install -e .

# 2. Configure your API key
cp .env.example .env
# Edit .env and set OPENAI_API_KEY

# 3. Run the debate
python -m src.main
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | *(required)* | Your API key |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | Override for compatible providers (Groq, OpenRouter, local) |
| `MODEL_NAME` | `gpt-4o` | Model to use |

## How It Works

1. You enter a debate statement
2. **Agent FOR** presents an opening argument with evidence
3. **Agent AGAINST** counters with its own evidence and rebuts Agent FOR
4. This alternates for **6 total rounds** (3 each)
5. Each agent sees the full debate history and strengthens its case each round

## Running Tests

```bash
python -m pytest tests/ -v
```
