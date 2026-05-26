# Testing Guide for AI Toys

## Quick Start

Run all tests:
```bash
pytest test_*.py -v
```

## Test Coverage

### CLI Toys (bedtime_story_generator.py, language_learning_buddy.py)

**37 tests** covering:
- **Unit tests** — Individual function behavior (TTS setup, LLM calls, parsing)
- **Mock tests** — Error handling and edge cases (timeouts, network errors, unknown audio)
- **Integration tests** — Full end-to-end flows with mocked dependencies
- **Quality checks** — Prompt verification and output validation

Run:
```bash
pytest test_bedtime_story_generator.py test_language_learning_buddy.py -v
```

### Web Toy (bedtime_story_web.py)

**24 tests** covering:
- **API endpoint tests** — Story generation with various inputs
- **Error handling** — Missing data, LLM failures, malformed requests
- **HTML/UI tests** — Presence of buttons, forms, and Web Speech API code
- **Browser compatibility** — Checks for cross-browser support

Run:
```bash
pytest test_bedtime_story_web.py -v
```

## Manual Testing

### Web App Testing

1. **Start the server:**
   ```bash
   python bedtime_story_web.py
   ```
   Open `http://localhost:5000` in Chrome/Edge/Safari

2. **Test voice input (requires microphone):**
   - Click the 🎤 "Speak" button
   - Say a theme like "a sleepy dragon"
   - Verify it appears in the input field
   - Click "Generate Story"

3. **Test text input:**
   - Type a theme directly into the input
   - Click "Generate Story"
   - Verify the story appears

4. **Test voice output:**
   - After story is generated, click 🔊 "Listen to Story"
   - Verify story is narrated in your browser
   - Test Stop button

5. **Test example themes:**
   - Click any example theme tag (e.g., "magical forest")
   - Verify it fills the input field

6. **Test responsive design:**
   - Resize browser to test mobile layout
   - Verify buttons and text are still readable

7. **Test error handling:**
   - Disconnect LLM backend (stop Ollama)
   - Try to generate story
   - Verify error message appears

### CLI Toy Testing

1. **Bedtime Story Generator:**
   ```bash
   # Requires microphone and audio output
   python bedtime_story_generator.py --model <your_model>
   
   # Test mode (no speech)
   python bedtime_story_generator.py --test "magical forest"
   ```

2. **Language Learning Buddy:**
   ```bash
   # Requires microphone
   python language_learning_buddy.py --language Spanish --model <your_model>
   
   # Test mode
   python language_learning_buddy.py --language Spanish --test "Hola"
   ```

## Environment Setup

### LLM Backend

Set up one of:

**Option 1: Ollama (recommended for testing)**
```bash
# Install: https://ollama.ai
ollama serve  # in one terminal
# In another terminal, run toys
```

**Option 2: OpenRouter (requires API key)**
```bash
export OPENROUTER_API_KEY=your_key_here
python bedtime_story_web.py
```

**Option 3: LM Studio**
```bash
# LM Studio server on localhost:1234
export LLM_BASE_URL=http://localhost:1234/v1
export LLM_API_KEY=lm-studio
python bedtime_story_web.py
```

### Dependencies

For testing (no audio hardware needed):
```bash
pip install -r requirements.txt
# or specifically:
pip install pytest openai pyttsx3 SpeechRecognition flask
```

For full functionality (with live audio):
```bash
pip install -r requirements.txt
pip install pyaudio  # May require portaudio development headers
```

## Test Examples

### Run a single test class:
```bash
pytest test_bedtime_story_web.py::TestFlaskApp -v
```

### Run a single test:
```bash
pytest test_bedtime_story_web.py::TestFlaskApp::test_generate_story_success -v
```

### Run with coverage:
```bash
pip install pytest-cov
pytest test_*.py --cov=. --cov-report=html
# Open htmlcov/index.html
```

### Run with verbose output:
```bash
pytest test_*.py -vv -s
```

## Continuous Testing

Watch for changes and rerun tests:
```bash
pip install pytest-watch
ptw test_*.py
```

## Browser Compatibility

| Browser | Web Speech API | Status |
|---------|---|---|
| Chrome | ✅ | Fully supported |
| Edge | ✅ | Fully supported |
| Safari | ✅ | Supported (iOS 14.5+) |
| Firefox | ⚠️ | Partial (TTS only) |
| Opera | ✅ | Supported |

## Known Limitations

1. **Web Speech API** — Not available in all browsers; gracefully falls back to text input
2. **Microphone access** — Requires HTTPS in production (localhost works)
3. **Offline operation** — Requires LLM backend running locally (Ollama, etc.)
4. **Audio hardware** — CLI toys (bedtime_story_generator.py, language_learning_buddy.py) require speakers/microphone

## Debugging

### Enable Flask debug mode:
```bash
python bedtime_story_web.py --debug
```

### Check LLM backend:
```bash
curl http://localhost:11434/api/tags  # Ollama
```

### View browser console:
- Press F12 in Chrome/Edge/Safari
- Go to Console tab
- Look for JavaScript errors

### Test API directly:
```bash
curl -X POST http://localhost:5000/api/generate-story \
  -H "Content-Type: application/json" \
  -d '{"theme":"a sleepy dragon"}'
```
