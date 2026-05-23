"""
Bedtime Story Generator — speak a theme or character, get a calm story narrated back to you.

The toy listens for your voice input, generates a personalized bedtime story using an LLM,
then narrates it aloud in a slow, soothing voice.

Run:
    python bedtime_story_generator.py
    python bedtime_story_generator.py --voice 2  # voice 0-2 for different tones
    python bedtime_story_generator.py --model mistral

Controls: speak your theme/character, 'quit' to exit.
"""

from __future__ import annotations

import argparse
import sys
import time

import pyttsx3
import speech_recognition as sr

from llm_backend import LLMBackend, default_backend


def setup_tts(voice_id: int = 0, rate: int = 100) -> pyttsx3.Engine:
    """Initialize text-to-speech engine with calm, slow settings."""
    engine = pyttsx3.init()

    voices = engine.getProperty("voices")
    if 0 <= voice_id < len(voices):
        engine.setProperty("voice", voices[voice_id].id)

    engine.setProperty("rate", rate)  # Slower speech (default ~200)
    engine.setProperty("volume", 0.9)

    return engine


def listen_for_input() -> str:
    """Listen for speech input and return transcribed text."""
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 4000

    with sr.Microphone() as source:
        print("🎤 Listening... (speak your story theme or character)")
        try:
            audio = recognizer.listen(source, timeout=10)
        except sr.WaitTimeoutError:
            return ""

    try:
        text = recognizer.recognize_google(audio)
        print(f"📝 You said: {text}")
        return text
    except sr.UnknownValueError:
        print("Sorry, I couldn't understand that. Please try again.")
        return ""
    except sr.RequestError:
        print("Mic connection failed. Make sure you have internet or use --offline mode.")
        return ""


def generate_bedtime_story(llm: LLMBackend, theme: str) -> str:
    """Generate a short, soothing bedtime story based on the theme."""
    system_prompt = """You are a gentle storyteller creating bedtime stories for adults and children.
Your stories are:
- Calming and peaceful, no scary or stressful elements
- 2-3 paragraphs long (not too long, relaxing to listen to)
- Dreamy and imaginative
- End with a soft, comforting conclusion that encourages sleep

Write in a warm, soothing narrative voice."""

    user_prompt = f"Please tell me a bedtime story about: {theme}"

    print("\n✨ Generating your story...")
    story = llm.complete(user_prompt, system=system_prompt, max_tokens=300)
    return story.strip()


def narrate_story(engine: pyttsx3.Engine, story: str) -> None:
    """Read the story aloud with TTS."""
    print("\n🌙 Narrating your story...\n")
    print(f"📖 Story:\n{story}\n")
    engine.say(story)
    engine.runAndWait()


def main():
    parser = argparse.ArgumentParser(description="Bedtime Story Generator with voice input/output")
    parser.add_argument("--backend", default="openai", help="LLM backend (openai or llamacpp)")
    parser.add_argument("--model", help="Model name or path")
    parser.add_argument("--base-url", help="Base URL for openai backend")
    parser.add_argument("--api-key", help="API key")
    parser.add_argument("--voice", type=int, default=0, help="Voice ID (0-2)")
    parser.add_argument("--rate", type=int, default=100, help="Speech rate (50-200)")
    parser.add_argument("--test", help="Test mode: provide story text directly (no speech)")

    args = parser.parse_args()

    llm = default_backend(
        backend=args.backend,
        model=args.model,
        base_url=args.base_url,
        api_key=args.api_key,
    )

    tts_engine = setup_tts(voice_id=args.voice, rate=args.rate)

    print("🌙 Bedtime Story Generator 🌙")
    print("=" * 50)
    print("Speak your story theme (e.g., 'a sleepy dragon', 'starlight forest')")
    print("or type 'quit' to exit.\n")

    while True:
        # Get theme from user
        if args.test:
            theme = args.test
            args.test = None
        else:
            try:
                theme = listen_for_input()
            except KeyboardInterrupt:
                print("\nGoodnight! 🌙")
                break

        if not theme or theme.lower() == "quit":
            print("\nGoodnight! 🌙")
            break

        # Generate and narrate story
        story = generate_bedtime_story(llm, theme)
        narrate_story(tts_engine, story)

        print("\n" + "=" * 50)
        print("Ready for another story? Speak a new theme or say 'quit'.\n")


if __name__ == "__main__":
    main()
