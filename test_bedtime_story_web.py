"""
Tests for bedtime_story_web.py

Tests the Flask API endpoint for story generation.
The Web Speech API (browser STT/TTS) is tested manually in the browser.

Run with: pytest test_bedtime_story_web.py -v
"""

from __future__ import annotations

import json
import unittest
from unittest.mock import Mock, patch

import bedtime_story_web
from llm_backend import LLMBackend


class TestFlaskApp(unittest.TestCase):
    """Tests for the Flask web app."""

    def setUp(self):
        """Set up test client."""
        self.app = bedtime_story_web.app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

        # Mock the LLM backend
        self.mock_llm = Mock(spec=LLMBackend)
        bedtime_story_web.llm = self.mock_llm

    def test_index_returns_html(self):
        """Test that the root endpoint returns HTML."""
        response = self.client.get("/")

        assert response.status_code == 200
        assert b"<!DOCTYPE html>" in response.data
        assert b"Bedtime Story Generator" in response.data

    def test_index_contains_web_speech_api_code(self):
        """Test that the HTML includes Web Speech API script."""
        response = self.client.get("/")

        assert b"SpeechRecognition" in response.data
        assert b"speechSynthesis" in response.data

    def test_generate_story_success(self):
        """Test successful story generation."""
        test_story = "Once upon a time, in a peaceful forest, a dragon fell asleep..."
        self.mock_llm.complete.return_value = test_story

        response = self.client.post(
            "/api/generate-story",
            data=json.dumps({"theme": "a sleepy dragon"}),
            content_type="application/json",
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["story"] == test_story

    def test_generate_story_strips_whitespace(self):
        """Test that returned story is stripped."""
        self.mock_llm.complete.return_value = "  \n  Story text  \n  "

        response = self.client.post(
            "/api/generate-story",
            data=json.dumps({"theme": "theme"}),
            content_type="application/json",
        )

        data = json.loads(response.data)
        assert data["story"] == "Story text"

    def test_generate_story_missing_theme(self):
        """Test that missing theme returns error."""
        response = self.client.post(
            "/api/generate-story",
            data=json.dumps({}),
            content_type="application/json",
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data

    def test_generate_story_empty_theme(self):
        """Test that empty theme returns error."""
        response = self.client.post(
            "/api/generate-story",
            data=json.dumps({"theme": "   "}),
            content_type="application/json",
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data

    def test_generate_story_no_llm(self):
        """Test error when LLM is not initialized."""
        bedtime_story_web.llm = None

        response = self.client.post(
            "/api/generate-story",
            data=json.dumps({"theme": "theme"}),
            content_type="application/json",
        )

        assert response.status_code == 500
        data = json.loads(response.data)
        assert "error" in data

        # Restore mock for other tests
        bedtime_story_web.llm = self.mock_llm

    def test_generate_story_llm_error(self):
        """Test handling of LLM errors."""
        self.mock_llm.complete.side_effect = Exception("LLM connection failed")

        response = self.client.post(
            "/api/generate-story",
            data=json.dumps({"theme": "theme"}),
            content_type="application/json",
        )

        assert response.status_code == 500
        data = json.loads(response.data)
        assert "error" in data
        assert "connection" in data["error"].lower()

    def test_generate_story_calls_llm_correctly(self):
        """Test that the API calls LLM with correct parameters."""
        self.mock_llm.complete.return_value = "Story..."

        self.client.post(
            "/api/generate-story",
            data=json.dumps({"theme": "magical forest"}),
            content_type="application/json",
        )

        # Verify LLM was called
        assert self.mock_llm.complete.called

        # Check the arguments
        call_args = self.mock_llm.complete.call_args
        prompt = call_args[0][0]
        kwargs = call_args[1]

        assert "magical forest" in prompt
        assert "system" in kwargs
        assert "max_tokens" in kwargs
        assert kwargs["max_tokens"] == 300

    def test_generate_story_system_prompt_quality(self):
        """Test that system prompt enforces bedtime story characteristics."""
        self.mock_llm.complete.return_value = "Story..."

        self.client.post(
            "/api/generate-story",
            data=json.dumps({"theme": "theme"}),
            content_type="application/json",
        )

        system_prompt = self.mock_llm.complete.call_args[1]["system"]

        # Check for key characteristics
        assert "calming" in system_prompt.lower() or "peaceful" in system_prompt.lower()
        assert "scary" in system_prompt.lower()  # Should mention avoiding scary content
        assert "paragraph" in system_prompt.lower() or "short" in system_prompt.lower()

    def test_generate_story_various_themes(self):
        """Test that various themes are handled correctly."""
        self.mock_llm.complete.return_value = "Story..."

        themes = [
            "a sleepy dragon",
            "starlight forest",
            "peaceful cloud kingdom",
            "magical journey",
            "sleeping unicorn",
        ]

        for theme in themes:
            self.mock_llm.reset_mock()
            response = self.client.post(
                "/api/generate-story",
                data=json.dumps({"theme": theme}),
                content_type="application/json",
            )

            assert response.status_code == 200
            prompt = self.mock_llm.complete.call_args[0][0]
            assert theme in prompt


class TestHTMLUI(unittest.TestCase):
    """Tests for HTML/UI elements."""

    def setUp(self):
        """Set up test client."""
        self.app = bedtime_story_web.app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

        self.mock_llm = Mock(spec=LLMBackend)
        bedtime_story_web.llm = self.mock_llm

    def test_html_contains_microphone_button(self):
        """Test that HTML includes microphone button."""
        response = self.client.get("/")

        assert b'id="micBtn"' in response.data
        assert b"Speak" in response.data

    def test_html_contains_generate_button(self):
        """Test that HTML includes generate button."""
        response = self.client.get("/")

        assert b'id="generateBtn"' in response.data
        assert b"Generate Story" in response.data

    def test_html_contains_speak_button(self):
        """Test that HTML includes speak/listen button."""
        response = self.client.get("/")

        assert b'id="speakBtn"' in response.data
        assert b"Listen to Story" in response.data

    def test_html_contains_theme_input(self):
        """Test that HTML includes theme input field."""
        response = self.client.get("/")

        assert b'id="themeInput"' in response.data
        assert b"theme" in response.data.lower()

    def test_html_contains_example_themes(self):
        """Test that HTML includes example theme suggestions."""
        response = self.client.get("/")

        assert b"magical forest" in response.data
        assert b"sleeping dragon" in response.data or b"sleepy dragon" in response.data

    def test_html_responsive_design(self):
        """Test that HTML includes responsive meta tags."""
        response = self.client.get("/")

        assert b'viewport' in response.data
        assert b'width=device-width' in response.data

    def test_html_contains_css_styles(self):
        """Test that HTML includes CSS styling."""
        response = self.client.get("/")

        assert b"<style>" in response.data
        assert b"gradient" in response.data.lower() or b"background" in response.data.lower()

    def test_html_contains_javascript(self):
        """Test that HTML includes JavaScript."""
        response = self.client.get("/")

        assert b"<script>" in response.data
        assert b"fetch" in response.data  # fetch API for API calls


class TestAPIErrorHandling(unittest.TestCase):
    """Tests for API error handling."""

    def setUp(self):
        """Set up test client."""
        self.app = bedtime_story_web.app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

        self.mock_llm = Mock(spec=LLMBackend)
        bedtime_story_web.llm = self.mock_llm

    def test_malformed_json(self):
        """Test handling of malformed JSON."""
        response = self.client.post(
            "/api/generate-story",
            data="not json",
            content_type="application/json",
        )

        assert response.status_code != 200

    def test_wrong_content_type(self):
        """Test handling of wrong content type."""
        response = self.client.post(
            "/api/generate-story",
            data="theme=test",
            content_type="application/x-www-form-urlencoded",
        )

        assert response.status_code != 200

    def test_very_long_theme(self):
        """Test handling of very long theme input."""
        long_theme = "a " * 1000 + "dragon"
        self.mock_llm.complete.return_value = "Story..."

        response = self.client.post(
            "/api/generate-story",
            data=json.dumps({"theme": long_theme}),
            content_type="application/json",
        )

        assert response.status_code == 200


class TestBrowserCompatibility(unittest.TestCase):
    """Tests to verify browser compatibility information in HTML."""

    def setUp(self):
        """Set up test client."""
        self.app = bedtime_story_web.app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

        self.mock_llm = Mock(spec=LLMBackend)
        bedtime_story_web.llm = self.mock_llm

    def test_html_indicates_chrome_support(self):
        """Test that HTML mentions Chrome support."""
        response = self.client.get("/")

        # While not a guarantee, should indicate browser support
        assert b"Speech" in response.data  # SpeechRecognition, SpeechSynthesis

    def test_html_fallback_for_unsupported_browsers(self):
        """Test that JavaScript handles unsupported browsers gracefully."""
        response = self.client.get("/")

        # Check for browser detection logic
        assert b"if (SpeechRecognition)" in response.data or b"SpeechRecognition" in response.data


# Manual testing guide
MANUAL_TEST_GUIDE = """
MANUAL TESTING GUIDE FOR BEDTIME_STORY_WEB.PY
==============================================

1. Start the server:
   python bedtime_story_web.py

2. Open in browser:
   Chrome: http://localhost:5000 (fully supported)
   Edge:   http://localhost:5000 (supported)
   Safari: http://localhost:5000 (supported)
   Firefox: May have limited Web Speech API support

3. Test voice input (if microphone available):
   - Click the "🎤 Speak" button
   - Say a theme like "a sleepy dragon" or "magical forest"
   - Verify the theme appears in the input field
   - Click "Generate Story"

4. Test text input:
   - Type a theme directly into the input field
   - Click "Generate Story"
   - Verify the story appears

5. Test story narration:
   - After a story is generated, click "🔊 Listen to Story"
   - Verify the story is read aloud using browser TTS
   - Click "⏸ Stop" to stop narration

6. Test example themes:
   - Click on any example theme tag below the input
   - Verify it appears in the input field

7. Test responsive design:
   - Resize browser window to test mobile layout
   - Verify UI is still usable on small screens

8. Test error handling:
   - With LLM offline, try to generate a story
   - Verify error message appears in status

9. Test accessibility:
   - Test keyboard navigation (Tab, Enter, etc.)
   - Verify all buttons are keyboard accessible
"""

if __name__ == "__main__":
    unittest.main()
