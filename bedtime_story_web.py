"""
Bedtime Story Generator — Web version with browser-based STT/TTS.

A Flask web app with a beautiful UI. Uses:
- Web Speech API (browser STT) for theme input
- LLM backend for story generation
- Web Speech Synthesis API (browser TTS) for narration

Run:
    python bedtime_story_web.py
    Then open http://localhost:5000 in Chrome

Environment:
    LLM_BACKEND, LLM_MODEL, LLM_BASE_URL, LLM_API_KEY (same as other toys)
"""

from __future__ import annotations

import argparse
import sys
from flask import Flask, render_template_string, request, jsonify

from llm_backend import LLMBackend, default_backend

app = Flask(__name__)
llm: LLMBackend | None = None

# Inline HTML/CSS/JS for simplicity
TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🌙 Bedtime Story Generator</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            max-width: 600px;
            width: 100%;
            padding: 40px;
        }

        .header {
            text-align: center;
            margin-bottom: 40px;
        }

        .header h1 {
            font-size: 2.5em;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }

        .header p {
            color: #666;
            font-size: 1em;
        }

        .input-section {
            margin-bottom: 30px;
        }

        .label {
            display: block;
            font-weight: 600;
            margin-bottom: 15px;
            color: #333;
        }

        .input-group {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }

        input[type="text"] {
            flex: 1;
            min-width: 200px;
            padding: 12px 16px;
            border: 2px solid #ddd;
            border-radius: 10px;
            font-size: 1em;
            transition: border-color 0.3s;
        }

        input[type="text"]:focus {
            outline: none;
            border-color: #667eea;
        }

        button {
            padding: 12px 24px;
            border: none;
            border-radius: 10px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .btn-microphone {
            background: #ff6b6b;
            color: white;
            flex: 0 0 auto;
        }

        .btn-microphone:hover:not(:disabled) {
            background: #ee5a52;
            transform: translateY(-2px);
        }

        .btn-microphone:disabled {
            background: #ccc;
            cursor: not-allowed;
        }

        .btn-generate {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            flex: 1;
            min-width: 150px;
            justify-content: center;
        }

        .btn-generate:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        }

        .btn-generate:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .btn-speak {
            background: #4ecdc4;
            color: white;
            margin-top: 15px;
            width: 100%;
            justify-content: center;
        }

        .btn-speak:hover:not(:disabled) {
            background: #45b7aa;
            transform: translateY(-2px);
        }

        .btn-speak:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .status {
            text-align: center;
            min-height: 20px;
            margin-bottom: 10px;
            font-size: 0.9em;
        }

        .status.listening {
            color: #ff6b6b;
            font-weight: 600;
        }

        .status.generating {
            color: #667eea;
            font-weight: 600;
        }

        .status.speaking {
            color: #4ecdc4;
            font-weight: 600;
        }

        .status.error {
            color: #e74c3c;
            font-weight: 600;
        }

        .story-section {
            margin-top: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
            border-left: 4px solid #667eea;
            display: none;
        }

        .story-section.visible {
            display: block;
            animation: fadeIn 0.5s ease-in;
        }

        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .story-title {
            font-weight: 600;
            color: #667eea;
            margin-bottom: 15px;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .story-text {
            color: #444;
            line-height: 1.8;
            font-size: 1.05em;
        }

        .mic-indicator {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #ff6b6b;
            margin-right: 6px;
            animation: pulse 1s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        .examples {
            margin-top: 15px;
            padding: 15px;
            background: #f0f0f0;
            border-radius: 10px;
            font-size: 0.9em;
            color: #666;
        }

        .examples strong {
            color: #333;
        }

        .examples-list {
            margin-top: 8px;
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }

        .example-tag {
            background: white;
            padding: 4px 10px;
            border-radius: 5px;
            font-size: 0.85em;
            cursor: pointer;
            transition: all 0.2s;
            border: 1px solid #ddd;
        }

        .example-tag:hover {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌙 Bedtime Story Generator</h1>
            <p>Speak a theme or character to get a calming story narrated back to you</p>
        </div>

        <div class="input-section">
            <label class="label">What story would you like?</label>

            <div class="input-group">
                <input
                    type="text"
                    id="themeInput"
                    placeholder="e.g., 'a sleepy dragon' or 'starlight forest'"
                    autocomplete="off"
                >
                <button class="btn-microphone" id="micBtn" title="Click to listen for your theme">
                    <span id="micIcon">🎤</span>
                    <span id="micText">Speak</span>
                </button>
            </div>

            <div class="status" id="status"></div>

            <div class="examples">
                <strong>✨ Try these themes:</strong>
                <div class="examples-list">
                    <span class="example-tag">a magical forest</span>
                    <span class="example-tag">sleeping dragon</span>
                    <span class="example-tag">starlight journey</span>
                    <span class="example-tag">peaceful cloud kingdom</span>
                </div>
            </div>
        </div>

        <button class="btn-generate" id="generateBtn" disabled>Generate Story</button>

        <div class="story-section" id="storySection">
            <div class="story-title">Your Story</div>
            <div class="story-text" id="storyText"></div>
            <button class="btn-speak" id="speakBtn">
                🔊 Listen to Story
            </button>
        </div>
    </div>

    <script>
        const themeInput = document.getElementById('themeInput');
        const micBtn = document.getElementById('micBtn');
        const generateBtn = document.getElementById('generateBtn');
        const speakBtn = document.getElementById('speakBtn');
        const status = document.getElementById('status');
        const storySection = document.getElementById('storySection');
        const storyText = document.getElementById('storyText');

        let isListening = false;
        let recognition = null;

        // Check if Web Speech API is supported
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = true;
            recognition.lang = 'en-US';

            recognition.onstart = () => {
                isListening = true;
                micBtn.disabled = true;
                status.className = 'status listening';
                status.innerHTML = '<span class="mic-indicator"></span>Listening...';
                micBtn.style.opacity = '0.6';
            };

            recognition.onresult = (event) => {
                let interim = '';
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    const transcript = event.results[i][0].transcript;
                    if (event.results[i].isFinal) {
                        themeInput.value = transcript;
                        generateBtn.disabled = false;
                    } else {
                        interim += transcript;
                    }
                }
                if (interim) themeInput.placeholder = interim;
            };

            recognition.onend = () => {
                isListening = false;
                micBtn.disabled = false;
                micBtn.style.opacity = '1';
                if (themeInput.value) {
                    status.innerHTML = '';
                } else {
                    status.innerHTML = '';
                }
            };

            recognition.onerror = (event) => {
                isListening = false;
                micBtn.disabled = false;
                micBtn.style.opacity = '1';
                status.className = 'status error';
                status.innerHTML = `❌ Error: ${event.error}`;
            };
        } else {
            micBtn.style.display = 'none';
        }

        // Microphone button
        micBtn.addEventListener('click', () => {
            if (recognition) {
                if (isListening) {
                    recognition.stop();
                } else {
                    themeInput.value = '';
                    generateBtn.disabled = true;
                    recognition.start();
                }
            }
        });

        // Enable generate button when text is entered
        themeInput.addEventListener('input', () => {
            generateBtn.disabled = themeInput.value.trim() === '';
        });

        // Example tags
        document.querySelectorAll('.example-tag').forEach(tag => {
            tag.addEventListener('click', () => {
                themeInput.value = tag.textContent.trim();
                generateBtn.disabled = false;
            });
        });

        // Generate story button
        generateBtn.addEventListener('click', async () => {
            const theme = themeInput.value.trim();
            if (!theme) return;

            generateBtn.disabled = true;
            status.className = 'status generating';
            status.innerHTML = '✨ Generating your story...';
            storySection.classList.remove('visible');

            try {
                const response = await fetch('/api/generate-story', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ theme })
                });

                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }

                const data = await response.json();

                if (data.error) {
                    throw new Error(data.error);
                }

                storyText.textContent = data.story;
                storySection.classList.add('visible');
                status.innerHTML = '🌟 Story ready! Click "Listen to Story" to hear it narrated.';
                status.className = 'status';

            } catch (error) {
                status.className = 'status error';
                status.innerHTML = `❌ Error: ${error.message}`;
            } finally {
                generateBtn.disabled = false;
            }
        });

        // Speak button using Web Speech Synthesis API
        speakBtn.addEventListener('click', () => {
            const story = storyText.textContent;
            if (!story) return;

            if (window.speechSynthesis.speaking) {
                window.speechSynthesis.cancel();
                speakBtn.textContent = '🔊 Listen to Story';
                return;
            }

            const utterance = new SpeechSynthesisUtterance(story);
            utterance.rate = 0.9; // Slightly slower for relaxation
            utterance.pitch = 1;
            utterance.volume = 1;

            speakBtn.textContent = '⏸ Stop';
            status.className = 'status speaking';
            status.innerHTML = '🔊 Narrating your story...';

            utterance.onend = () => {
                speakBtn.textContent = '🔊 Listen to Story';
                status.innerHTML = '';
                status.className = 'status';
            };

            window.speechSynthesis.speak(utterance);
        });

        // Allow Enter key to generate
        themeInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !generateBtn.disabled) {
                generateBtn.click();
            }
        });
    </script>
</body>
</html>
"""


@app.route("/")
def index():
    """Serve the web app."""
    return render_template_string(TEMPLATE)


@app.route("/api/generate-story", methods=["POST"])
def generate_story():
    """Generate a bedtime story from a theme."""
    try:
        data = request.json
        theme = data.get("theme", "").strip()

        if not theme:
            return jsonify({"error": "Theme is required"}), 400

        if not llm:
            return jsonify({"error": "LLM backend not initialized"}), 500

        system_prompt = """You are a gentle storyteller creating bedtime stories.
Your stories are:
- Calming and peaceful, no scary or stressful elements
- 2-3 paragraphs long (not too long, relaxing to listen to)
- Dreamy and imaginative
- End with a soft, comforting conclusion

Write in a warm, soothing narrative voice."""

        user_prompt = f"Please tell me a bedtime story about: {theme}"

        story = llm.complete(user_prompt, system=system_prompt, max_tokens=300)
        return jsonify({"story": story.strip()})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


def main():
    parser = argparse.ArgumentParser(description="Bedtime Story Generator — Web Version")
    parser.add_argument("--host", default="127.0.0.1", help="Host to listen on")
    parser.add_argument("--port", type=int, default=5000, help="Port to listen on")
    parser.add_argument("--debug", action="store_true", help="Enable Flask debug mode")

    args = parser.parse_args()

    global llm
    llm = default_backend()

    print(f"\n🌙 Bedtime Story Generator (Web)")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"🌐 Open: http://{args.host}:{args.port}")
    print(f"🎯 Supports Chrome, Edge, Safari")
    print(f"📝 Uses Web Speech API for voice input/output\n")

    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
