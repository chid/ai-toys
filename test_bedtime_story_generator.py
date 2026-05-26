"""
Tests for bedtime_story_generator.py

Covers unit tests, mocked tests (microphone/TTS), and integration tests.
Run with: pytest test_bedtime_story_generator.py -v
"""

from __future__ import annotations

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import io

from bedtime_story_generator import (
    setup_tts,
    generate_bedtime_story,
    narrate_story,
    listen_for_input,
)
from llm_backend import LLMBackend


class TestSetupTTS(unittest.TestCase):
    """Unit tests for TTS engine setup."""

    @patch("pyttsx3.init")
    def test_setup_tts_default(self, mock_init):
        """Test TTS engine initializes with default settings."""
        mock_engine = Mock()
        mock_engine.getProperty.return_value = [Mock(id="voice_0"), Mock(id="voice_1")]
        mock_init.return_value = mock_engine

        engine = setup_tts()

        mock_engine.setProperty.assert_any_call("rate", 100)
        mock_engine.setProperty.assert_any_call("volume", 0.9)
        assert engine is not None

    @patch("pyttsx3.init")
    def test_setup_tts_custom_voice_and_rate(self, mock_init):
        """Test TTS engine with custom voice and rate."""
        mock_engine = Mock()
        mock_engine.getProperty.return_value = [Mock(id="voice_0"), Mock(id="voice_1"), Mock(id="voice_2")]
        mock_init.return_value = mock_engine

        engine = setup_tts(voice_id=1, rate=80)

        mock_engine.setProperty.assert_any_call("rate", 80)
        mock_engine.setProperty.assert_any_call("volume", 0.9)

    @patch("pyttsx3.init")
    def test_setup_tts_voice_out_of_range(self, mock_init):
        """Test TTS with voice ID beyond available voices."""
        mock_engine = Mock()
        mock_engine.getProperty.return_value = [Mock(id="voice_0")]
        mock_init.return_value = mock_engine

        engine = setup_tts(voice_id=5)

        # Should not fail, just use default
        assert engine is not None


class TestGenerateBedtimeStory(unittest.TestCase):
    """Unit tests for story generation."""

    def setUp(self):
        """Create a mock LLM backend."""
        self.mock_llm = Mock(spec=LLMBackend)

    def test_generate_story_returns_string(self):
        """Test that story generation returns a non-empty string."""
        test_story = "Once upon a time, a dragon fell asleep on a soft cloud..."
        self.mock_llm.complete.return_value = test_story

        result = generate_bedtime_story(self.mock_llm, "a sleepy dragon")

        assert isinstance(result, str)
        assert len(result) > 0
        assert "dragon" in result.lower()

    def test_generate_story_calls_llm_with_system_prompt(self):
        """Test that system prompt is passed correctly."""
        self.mock_llm.complete.return_value = "A peaceful story..."

        generate_bedtime_story(self.mock_llm, "magical forest")

        call_args = self.mock_llm.complete.call_args
        assert call_args is not None
        assert "forest" in call_args[0][0]
        assert "system" in call_args[1]
        system_prompt = call_args[1]["system"]
        assert "bedtime" in system_prompt.lower()
        assert "calming" in system_prompt.lower()

    def test_generate_story_respects_max_tokens(self):
        """Test that max_tokens is set appropriately."""
        self.mock_llm.complete.return_value = "Story..."

        generate_bedtime_story(self.mock_llm, "theme")

        call_args = self.mock_llm.complete.call_args
        assert call_args[1]["max_tokens"] == 300

    def test_generate_story_strips_whitespace(self):
        """Test that returned story is stripped of leading/trailing whitespace."""
        self.mock_llm.complete.return_value = "  \n  Story text here  \n  "

        result = generate_bedtime_story(self.mock_llm, "theme")

        assert result == "Story text here"


class TestNarrateStory(unittest.TestCase):
    """Unit tests for TTS narration."""

    def test_narrate_story_calls_tts_say_and_wait(self):
        """Test that narrate_story uses TTS engine correctly."""
        mock_engine = Mock()
        story = "Once upon a time..."

        narrate_story(mock_engine, story)

        mock_engine.say.assert_called_once_with(story)
        mock_engine.runAndWait.assert_called_once()

    @patch("sys.stdout", new_callable=io.StringIO)
    def test_narrate_story_prints_story(self, mock_stdout):
        """Test that narrate_story prints the story to console."""
        mock_engine = Mock()
        story = "A magical tale..."

        narrate_story(mock_engine, story)

        output = mock_stdout.getvalue()
        assert "A magical tale..." in output


class TestListenForInput(unittest.TestCase):
    """Tests for microphone input (mocked)."""

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    def test_listen_for_input_success(self, mock_recognizer_class, mock_microphone_class):
        """Test successful speech recognition."""
        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.recognize_google.return_value = "a sleeping dragon"

        result = listen_for_input()

        assert result == "a sleeping dragon"
        mock_recognizer.recognize_google.assert_called_once()

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    def test_listen_for_input_unknown_audio(self, mock_recognizer_class, mock_microphone_class):
        """Test handling of unrecognizable audio."""
        import speech_recognition as sr

        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.recognize_google.side_effect = sr.UnknownValueError()

        result = listen_for_input()

        assert result == ""

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    def test_listen_for_input_network_error(self, mock_recognizer_class, mock_microphone_class):
        """Test handling of network errors."""
        import speech_recognition as sr

        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.recognize_google.side_effect = sr.RequestError("network error")

        result = listen_for_input()

        assert result == ""

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    def test_listen_for_input_timeout(self, mock_recognizer_class, mock_microphone_class):
        """Test handling of microphone timeout."""
        import speech_recognition as sr

        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.listen.side_effect = sr.WaitTimeoutError()

        result = listen_for_input()

        assert result == ""


class TestBedtimeStoryGeneratorIntegration(unittest.TestCase):
    """Integration tests with a test LLM backend."""

    @patch("speech_recognition.Microphone")
    @patch("speech_recognition.Recognizer")
    @patch("pyttsx3.init")
    def test_full_story_generation_flow_mocked(self, mock_tts_init, mock_recognizer_class, mock_microphone_class):
        """Integration test: full flow with mocks (no actual LLM call)."""
        # Setup mocks
        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        mock_recognizer.recognize_google.return_value = "a magical forest"

        mock_engine = Mock()
        mock_tts_init.return_value = mock_engine

        # Create a mock LLM that returns a story
        mock_llm = Mock(spec=LLMBackend)
        test_story = "In a magical forest, the trees whispered ancient songs to the sleeping creatures..."
        mock_llm.complete.return_value = test_story

        # Simulate the flow
        theme = listen_for_input()
        assert theme == "a magical forest"

        story = generate_bedtime_story(mock_llm, theme)
        assert "magical forest" in mock_llm.complete.call_args[0][0]

        narrate_story(mock_engine, story)
        mock_engine.say.assert_called_once()


class TestBedtimeStoryQualityChecks(unittest.TestCase):
    """Tests to verify story content quality (unit level)."""

    def setUp(self):
        self.mock_llm = Mock(spec=LLMBackend)

    def test_story_avoids_scary_content_in_prompt(self):
        """Test that system prompt instructs avoiding scary content."""
        self.mock_llm.complete.return_value = "A calm story..."

        generate_bedtime_story(self.mock_llm, "theme")

        system_prompt = self.mock_llm.complete.call_args[1]["system"]
        assert "scary" in system_prompt.lower() or "stressful" in system_prompt.lower()

    def test_story_emphasizes_calmness_in_prompt(self):
        """Test that system prompt emphasizes calming nature."""
        self.mock_llm.complete.return_value = "A peaceful story..."

        generate_bedtime_story(self.mock_llm, "theme")

        system_prompt = self.mock_llm.complete.call_args[1]["system"]
        assert "calm" in system_prompt.lower() or "sooth" in system_prompt.lower()

    def test_story_length_constraint_in_prompt(self):
        """Test that prompt constraints story to 2-3 paragraphs."""
        self.mock_llm.complete.return_value = "Short story..."

        generate_bedtime_story(self.mock_llm, "theme")

        system_prompt = self.mock_llm.complete.call_args[1]["system"]
        assert "paragraph" in system_prompt.lower() or "short" in system_prompt.lower()


if __name__ == "__main__":
    unittest.main()
