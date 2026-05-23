"""
Language Learning Buddy — practice languages with voice-based feedback.

Speak phrases in your target language. The tool transcribes your speech,
provides pronunciation corrections, grammar feedback, and reads corrections
aloud for you to hear native pronunciation.

Run:
    python language_learning_buddy.py --language Spanish
    python language_learning_buddy.py --language French --level intermediate

Controls: speak a phrase in your target language, 'quit' or 'exit' to stop.
"""

from __future__ import annotations

import argparse
import sys

import pyttsx3
import speech_recognition as sr

from llm_backend import LLMBackend, default_backend


def setup_tts() -> pyttsx3.Engine:
    """Initialize text-to-speech engine."""
    engine = pyttsx3.init()
    engine.setProperty("rate", 130)  # Moderate speed for clarity
    engine.setProperty("volume", 0.9)
    return engine


def listen_for_phrase() -> str:
    """Listen for speech input and return transcribed text."""
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 4000

    with sr.Microphone() as source:
        print("🎤 Listening... (speak in your target language)")
        try:
            audio = recognizer.listen(source, timeout=15)
        except sr.WaitTimeoutError:
            return ""

    try:
        text = recognizer.recognize_google(audio)
        print(f"📝 You said: \"{text}\"")
        return text
    except sr.UnknownValueError:
        print("❌ Could not understand that. Please try again.")
        return ""
    except sr.RequestError:
        print("❌ Connection failed. Make sure you have internet access.")
        return ""


def provide_feedback(llm: LLMBackend, phrase: str, language: str, level: str) -> dict[str, str]:
    """Get pronunciation and grammar feedback from the LLM."""
    system_prompt = f"""You are a patient language teacher helping someone learn {language} at {level} level.

For the phrase the user speaks:
1. Analyze pronunciation (based on spelling/context)
2. Check grammar and usage
3. Provide a corrected version
4. Give a brief explanation of any errors

Respond in this exact format:
PHONETIC_FEEDBACK: [how to pronounce it correctly]
GRAMMAR_FEEDBACK: [any grammar issues and fixes]
CORRECTED_PHRASE: [the phrase as it should be written]
EXPLANATION: [brief teaching point about the language]
ENGLISH_TRANSLATION: [what the phrase means in English]
"""

    user_prompt = f"I said in {language}: \"{phrase}\"\n\nPlease provide feedback."

    print("\n✨ Analyzing your phrase...")
    response = llm.complete(user_prompt, system=system_prompt, max_tokens=250)

    # Parse the response
    feedback = {}
    for line in response.split("\n"):
        if ": " in line:
            key, value = line.split(": ", 1)
            feedback[key.strip()] = value.strip()

    return feedback


def display_and_narrate_feedback(engine: pyttsx3.Engine, feedback: dict[str, str], language: str) -> None:
    """Display feedback and narrate the corrected pronunciation."""
    print("\n" + "=" * 50)

    for key in [
        "PHONETIC_FEEDBACK",
        "GRAMMAR_FEEDBACK",
        "CORRECTED_PHRASE",
        "ENGLISH_TRANSLATION",
        "EXPLANATION",
    ]:
        if key in feedback:
            display_key = key.replace("_", " ")
            print(f"\n{display_key}:\n  {feedback[key]}")

    # Narrate the corrected phrase
    if "CORRECTED_PHRASE" in feedback:
        corrected = feedback["CORRECTED_PHRASE"]
        print(f"\n🔊 Listening to correct pronunciation:\n  {corrected}")
        engine.say(f"The correct way to say that in {language} is: {corrected}")
        engine.runAndWait()

    print("\n" + "=" * 50)


def main():
    parser = argparse.ArgumentParser(
        description="Language Learning Buddy — voice-based language practice with AI feedback"
    )
    parser.add_argument("--language", default="Spanish", help="Target language to practice")
    parser.add_argument("--level", default="beginner", help="Proficiency level (beginner, intermediate, advanced)")
    parser.add_argument("--backend", default="openai", help="LLM backend (openai or llamacpp)")
    parser.add_argument("--model", help="Model name or path")
    parser.add_argument("--base-url", help="Base URL for openai backend")
    parser.add_argument("--api-key", help="API key")
    parser.add_argument("--test", help="Test mode: provide phrase directly (no speech)")

    args = parser.parse_args()

    llm = default_backend(
        backend=args.backend,
        model=args.model,
        base_url=args.base_url,
        api_key=args.api_key,
    )

    tts_engine = setup_tts()

    print(f"🌍 Language Learning Buddy 🌍")
    print("=" * 50)
    print(f"Learning: {args.language} | Level: {args.level}")
    print("\nSpeak phrases in your target language.")
    print("Say 'quit' or 'exit' to stop.\n")

    while True:
        # Get phrase from user
        if args.test:
            phrase = args.test
            args.test = None
        else:
            try:
                phrase = listen_for_phrase()
            except KeyboardInterrupt:
                print("\n\nGreat practice session! Keep it up! 🎓")
                break

        if not phrase or phrase.lower() in ["quit", "exit"]:
            print("\n\nGreat practice session! Keep it up! 🎓")
            break

        # Get feedback and narrate correction
        feedback = provide_feedback(llm, phrase, args.language, args.level)
        display_and_narrate_feedback(tts_engine, feedback, args.language)

        print(f"\nReady for another phrase? Speak or say 'quit'.\n")


if __name__ == "__main__":
    main()
