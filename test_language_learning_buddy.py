"""
Tests for language_learning_buddy.py

Covers unit tests, mocked tests (microphone/TTS), and integration tests.
Run with: pytest test_language_learning_buddy.py -v
"""

from __future__ import annotations

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import io

from language_learning_buddy import (
    setup_tts,
    listen_for_phrase,
    provide_feedback,
    display_and_narrate_feedback,
)
from llm_backend import LLMBackend


class TestSetupTTSLanguageBuddy(unittest.TestCase):
    """Unit tests for TTS engine setup."""

    @patch("pyttsx3.init")
    def test_setup_tts_language_buddy(self, mock_init):
        """Test TTS engine initializes with language learning settings."""
        mock_engine = Mock()
        mock_init.return_value = mock_engine

        engine = setup_tts()

        # Language buddy uses moderate speed (130) vs bedtime (100)
        mock_engine.setProperty.assert_any_call("rate", 130)
        mock_engine.setProperty.assert_any_call("volume", 0.9)
        assert engine is not None


class TestListenForPhrase(unittest.TestCase):
    """Tests for microphone input (mocked)."""

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    def test_listen_for_phrase_success(self, mock_recognizer_class, mock_microphone_class):
        """Test successful speech recognition."""
        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.recognize_google.return_value = "Hola, ¿cómo estás?"

        result = listen_for_phrase()

        assert result == "Hola, ¿cómo estás?"
        mock_recognizer.recognize_google.assert_called_once()

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    def test_listen_for_phrase_unknown_audio(self, mock_recognizer_class, mock_microphone_class):
        """Test handling of unrecognizable audio."""
        import speech_recognition as sr

        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.recognize_google.side_effect = sr.UnknownValueError()

        result = listen_for_phrase()

        assert result == ""

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    def test_listen_for_phrase_network_error(self, mock_recognizer_class, mock_microphone_class):
        """Test handling of network errors."""
        import speech_recognition as sr

        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.recognize_google.side_effect = sr.RequestError("network error")

        result = listen_for_phrase()

        assert result == ""

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    def test_listen_for_phrase_timeout(self, mock_recognizer_class, mock_microphone_class):
        """Test handling of microphone timeout."""
        import speech_recognition as sr

        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.listen.side_effect = sr.WaitTimeoutError()

        result = listen_for_phrase()

        assert result == ""


class TestProvideFeedback(unittest.TestCase):
    """Unit tests for feedback generation."""

    def setUp(self):
        """Create a mock LLM backend."""
        self.mock_llm = Mock(spec=LLMBackend)

    def test_provide_feedback_returns_dict(self):
        """Test that feedback is returned as a dictionary."""
        feedback_text = """PHONETIC_FEEDBACK: OH-lah STAHN-doh bwey-no
GRAMMAR_FEEDBACK: Correct!
CORRECTED_PHRASE: Olá, estou bem.
ENGLISH_TRANSLATION: Hello, I am well.
EXPLANATION: Standard Portuguese greeting."""

        self.mock_llm.complete.return_value = feedback_text

        result = provide_feedback(self.mock_llm, "Olá estou bem", "Portuguese", "beginner")

        assert isinstance(result, dict)
        assert "PHONETIC_FEEDBACK" in result
        assert "CORRECTED_PHRASE" in result

    def test_provide_feedback_parses_all_fields(self):
        """Test that all expected feedback fields are parsed."""
        feedback_text = """PHONETIC_FEEDBACK: test phonetic
GRAMMAR_FEEDBACK: test grammar
CORRECTED_PHRASE: test corrected
ENGLISH_TRANSLATION: test translation
EXPLANATION: test explanation"""

        self.mock_llm.complete.return_value = feedback_text

        result = provide_feedback(self.mock_llm, "test", "Spanish", "beginner")

        assert result["PHONETIC_FEEDBACK"] == "test phonetic"
        assert result["GRAMMAR_FEEDBACK"] == "test grammar"
        assert result["CORRECTED_PHRASE"] == "test corrected"
        assert result["ENGLISH_TRANSLATION"] == "test translation"
        assert result["EXPLANATION"] == "test explanation"

    def test_provide_feedback_calls_llm_with_language(self):
        """Test that language is included in the prompt."""
        self.mock_llm.complete.return_value = "PHONETIC_FEEDBACK: test\n"

        provide_feedback(self.mock_llm, "test phrase", "French", "intermediate")

        call_args = self.mock_llm.complete.call_args
        assert "French" in call_args[0][0]
        assert "intermediate" in call_args[1]["system"].lower()

    def test_provide_feedback_respects_max_tokens(self):
        """Test that max_tokens is set appropriately."""
        self.mock_llm.complete.return_value = "PHONETIC_FEEDBACK: test\n"

        provide_feedback(self.mock_llm, "test", "Spanish", "beginner")

        call_args = self.mock_llm.complete.call_args
        assert call_args[1]["max_tokens"] == 250

    def test_provide_feedback_handles_incomplete_fields(self):
        """Test graceful handling of missing fields."""
        feedback_text = """PHONETIC_FEEDBACK: feedback only
CORRECTED_PHRASE: corrected only"""

        self.mock_llm.complete.return_value = feedback_text

        result = provide_feedback(self.mock_llm, "test", "Spanish", "beginner")

        assert result["PHONETIC_FEEDBACK"] == "feedback only"
        assert result["CORRECTED_PHRASE"] == "corrected only"
        assert "GRAMMAR_FEEDBACK" not in result


class TestDisplayAndNarrateFeedback(unittest.TestCase):
    """Unit tests for feedback display and narration."""

    @patch("sys.stdout", new_callable=io.StringIO)
    def test_display_feedback_prints_all_fields(self, mock_stdout):
        """Test that all feedback fields are displayed."""
        mock_engine = Mock()
        feedback = {
            "PHONETIC_FEEDBACK": "OH-lah",
            "CORRECTED_PHRASE": "Olá",
            "ENGLISH_TRANSLATION": "Hello",
        }

        display_and_narrate_feedback(mock_engine, feedback, "Portuguese")

        output = mock_stdout.getvalue()
        assert "OH-lah" in output
        assert "Olá" in output
        assert "Hello" in output

    def test_display_feedback_narrates_corrected_phrase(self):
        """Test that corrected phrase is narrated via TTS."""
        mock_engine = Mock()
        feedback = {
            "CORRECTED_PHRASE": "Bonjour, comment allez-vous?",
        }

        display_and_narrate_feedback(mock_engine, feedback, "French")

        mock_engine.say.assert_called_once()
        call_text = mock_engine.say.call_args[0][0]
        assert "Bonjour" in call_text

    def test_display_feedback_handles_missing_corrected_phrase(self):
        """Test graceful handling when corrected phrase is missing."""
        mock_engine = Mock()
        feedback = {
            "PHONETIC_FEEDBACK": "some feedback",
        }

        # Should not raise an error
        display_and_narrate_feedback(mock_engine, feedback, "Spanish")

        mock_engine.say.assert_not_called()

    def test_display_feedback_narrates_in_target_language(self):
        """Test that narration includes target language name."""
        mock_engine = Mock()
        feedback = {
            "CORRECTED_PHRASE": "Das ist gut.",
        }

        display_and_narrate_feedback(mock_engine, feedback, "German")

        call_text = mock_engine.say.call_args[0][0]
        assert "German" in call_text
        assert "Das ist gut" in call_text


class TestLanguageLearningBuddyIntegration(unittest.TestCase):
    """Integration tests with a test LLM backend."""

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    @patch("pyttsx3.init")
    def test_full_learning_flow_mocked(self, mock_tts_init, mock_recognizer_class, mock_microphone_class):
        """Integration test: full flow with mocks (no actual LLM call)."""
        # Setup mocks
        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.recognize_google.return_value = "Quiero agua"

        mock_engine = Mock()
        mock_tts_init.return_value = mock_engine

        # Create a mock LLM that returns feedback
        mock_llm = Mock(spec=LLMBackend)
        feedback_response = """PHONETIC_FEEDBACK: KEE-eh-roh AH-gwah
GRAMMAR_FEEDBACK: Correct!
CORRECTED_PHRASE: Quiero agua.
ENGLISH_TRANSLATION: I want water.
EXPLANATION: Simple present tense request."""
        mock_llm.complete.return_value = feedback_response

        # Simulate the flow
        phrase = listen_for_phrase()
        assert phrase == "Quiero agua"

        feedback = provide_feedback(mock_llm, phrase, "Spanish", "beginner")
        assert "CORRECTED_PHRASE" in feedback

        display_and_narrate_feedback(mock_engine, feedback, "Spanish")
        mock_engine.say.assert_called_once()

    def test_feedback_parsing_robustness(self):
        """Test that feedback parser handles various formats."""
        mock_llm = Mock(spec=LLMBackend)

        # Feedback with extra whitespace and line breaks
        feedback_text = """PHONETIC_FEEDBACK:   extra spaces
CORRECTED_PHRASE: phrase here
EXPLANATION: explanation text"""

        mock_llm.complete.return_value = feedback_text

        result = provide_feedback(mock_llm, "test", "Spanish", "beginner")

        assert "extra spaces" in result["PHONETIC_FEEDBACK"]
        assert "phrase here" in result["CORRECTED_PHRASE"]


class TestLanguageLearningPromptQuality(unittest.TestCase):
    """Tests to verify prompt quality and language support."""

    def setUp(self):
        self.mock_llm = Mock(spec=LLMBackend)

    def test_prompt_includes_proficiency_level(self):
        """Test that proficiency level is used in the system prompt."""
        self.mock_llm.complete.return_value = "PHONETIC_FEEDBACK: test\n"

        provide_feedback(self.mock_llm, "test phrase", "Spanish", "advanced")

        system_prompt = self.mock_llm.complete.call_args[1]["system"]
        assert "advanced" in system_prompt.lower()

    def test_prompt_requests_structured_output(self):
        """Test that prompt requests structured feedback format."""
        self.mock_llm.complete.return_value = "PHONETIC_FEEDBACK: test\n"

        provide_feedback(self.mock_llm, "test phrase", "Spanish", "beginner")

        system_prompt = self.mock_llm.complete.call_args[1]["system"]
        assert "PHONETIC_FEEDBACK" in system_prompt
        assert "CORRECTED_PHRASE" in system_prompt

    def test_multiple_language_support(self):
        """Test that the tool works with different languages."""
        self.mock_llm.complete.return_value = "PHONETIC_FEEDBACK: test\n"

        languages = ["Spanish", "French", "German", "Japanese", "Mandarin"]

        for lang in languages:
            self.mock_llm.reset_mock()
            provide_feedback(self.mock_llm, "test", lang, "beginner")

            call_text = self.mock_llm.complete.call_args[0][0]
            assert lang in call_text

    def test_proficiency_levels(self):
        """Test that different proficiency levels are handled."""
        self.mock_llm.complete.return_value = "PHONETIC_FEEDBACK: test\n"

        levels = ["beginner", "intermediate", "advanced"]

        for level in levels:
            self.mock_llm.reset_mock()
            provide_feedback(self.mock_llm, "test", "Spanish", level)

            system_prompt = self.mock_llm.complete.call_args[1]["system"]
            assert level.lower() in system_prompt.lower()


if __name__ == "__main__":
    unittest.main()
