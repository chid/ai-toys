# AI Toys

A collection of single-file LLM applications demonstrating various usage patterns: multi-agent setups, stateful interactions, adversarial scenarios, tool-calling, and voice/web interfaces.

**Site:** https://chid.github.io/ai-toys/

## Quick Start

### Setup

```bash
uv sync            # or: pip install .
./setup_openrouter.sh  # or configure manually
```

### Run a Toy

```bash
# Debate two topics
python3 debate_club.py "tea vs coffee" --rounds 3

# Interactive dungeon adventure
python3 ai_dungeon.py

# Try to extract a secret from a guard
python3 prompt_injection_dojo.py

# Generate a bedtime story (with voice)
python3 bedtime_story_generator.py
```

## Available Toys

### Interactive Games
- **ai_dungeon.py** — Choose-your-own-adventure game with LLM-generated scenes
- **debate_club.py** — LLM personas debate any topic across multiple rounds
- **prompt_injection_dojo.py** — Red-team scenario: extract secrets from an LLM guard
- **code_archaeologist.py** — Analyze code and extract insights

### Voice & Web
- **bedtime_story_generator.py** — Speak a theme; get a calming story narrated aloud (TTS)
- **bedtime_story_web.py** — Flask web app version with browser-based STT/TTS
- **language_learning_buddy.py** — Practice languages with speech recognition and pronunciation feedback

### Structured Interactions
- **pen_pal.py** — Stateful correspondence: a persona writes letters that remember previous exchanges
- **debate_club.py** — Multi-round debates with persistent positions

### Specialized
- **llm_backend.py** — Core abstraction for all toys; handles model selection, API calls, and tool use

## Configuration

### Using OpenRouter

```bash
./setup_openrouter.sh
```

Creates `.env` with:
```bash
OPENROUTER_API_KEY=sk-...
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=openrouter/free
```

### Using Ollama (Default)

```bash
# Default: Ollama on localhost with llama3.2
python3 ai_dungeon.py

# Custom model
python3 debate_club.py "Python vs Rust" --model mistral

# Different Ollama server
LLM_BASE_URL=http://localhost:1234/v1 python3 code_archaeologist.py llm_backend.py

# Local .gguf file (requires llama-cpp-python)
python3 ai_dungeon.py --backend llamacpp --model-path ~/models/llama3-q4.gguf
```

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `LLM_BACKEND` | `openai` | Backend type: `openai`, `llamacpp` |
| `LLM_BASE_URL` | `http://localhost:11434/v1` | API endpoint |
| `LLM_MODEL` | `llama3.2` | Model name or path |
| `OPENROUTER_API_KEY` | (none) | OpenRouter authentication |

## Backends Supported

- **OpenAI** — Compatible with OpenAI API (includes OpenRouter, LM Studio, Ollama `/v1` endpoint)
- **Ollama** — Local `ollama serve` on localhost
- **llama.cpp** — Direct `.gguf` file loading (requires `llama-cpp-python`)

## Optional Dependencies

Install only what you need:

```bash
# For speech-to-text and text-to-speech
pip install pyttsx3 SpeechRecognition

# For live microphone input (bedtime_story_generator, language_learning_buddy)
pip install pyaudio

# For local .gguf files
CMAKE_ARGS="-DGGML_CUDA=on" pip install llama-cpp-python  # with GPU support

# For running tests
uv sync --extra dev  # or: pip install pytest
```

## Project Structure

- **llm_backend.py** — Core abstraction layer for LLM API calls and tool use
- **debate_club.py**, **ai_dungeon.py**, etc. — Individual toy applications
- **bedtime_story_web.py** — Flask web app with responsive UI
- **IDEAS.md** — Future toy ideas and patterns to explore
- **agy-ideas.md** — Testable single-file toy blueprints ([rendered site](https://chid.github.io/ai-toys/ideas.html))
- **TODO.md** — Planned features and improvements
- **pyproject.toml** / **uv.lock** — Dependencies (managed with uv)
- **docs/** — GitHub Pages site source

## Architecture

Each toy is self-contained, built on top of `llm_backend.py`, which handles:
- Model selection and backend abstraction
- API calls (streaming and non-streaming)
- Tool-calling loops (for agentic toys)
- Conversation memory per agent

## License

Unlicensed.
