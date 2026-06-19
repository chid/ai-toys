# Test Coverage Analysis - ai-toys

## Executive Summary

**Current Status:** 0% test coverage (0 tests, 2,292 lines of production code)

The codebase has no tests whatsoever. This analysis identifies critical areas for testing and proposes a phased testing strategy to improve code reliability and enable confident refactoring.

---

## Project Overview

The `ai-toys` repository is a collection of 9 Python modules (~2,300 LOC) demonstrating various LLM usage patterns:

| Module | Lines | Type | Purpose |
|--------|-------|------|---------|
| `llm_backend.py` | 430 | Core | Flexible LLM backend (OpenAI-compat, llama-cpp) |
| `bedtime_story_web.py` | 573 | Web App | Flask web UI + Web Speech API integration |
| `pen_pal.py` | 315 | Stateful | Long-running correspondence with file persistence |
| `prompt_injection_dojo.py` | 244 | Interactive Game | Educational red-team sandbox |
| `ai_dungeon.py` | 176 | Interactive Game | Text adventure with JSON state tracking |
| `language_learning_buddy.py` | 169 | Interactive | Voice-based language tutoring |
| `bedtime_story_generator.py` | 142 | CLI | Voice input → LLM → TTS story |
| `debate_club.py` | 130 | Interactive | Multi-persona debate simulation |
| `code_archaeologist.py` | 113 | CLI | Code analysis persona |

---

## Critical Test Gaps

### 1. **llm_backend.py** (430 lines) — HIGHEST PRIORITY

**Risk Level:** 🔴 CRITICAL

This is the foundation module used by all other toys. Any bugs here cascade across the entire codebase.

#### Key Functions Without Tests:
- **`_load_dotenv()`** (lines 29-59)
  - Reads `.env` file and parses KEY=VALUE pairs
  - Handles edge cases: missing file, malformed lines, comments, export statements, special characters
  - **Current gaps:** No tests for:
    - Comments and empty lines
    - Export prefix stripping
    - Shlex parsing with special characters and quotes
    - Invalid regex in key names
    - OSError handling
    - Overwriting existing environment variables (should not happen)

- **`_first_available_model()`** (lines 62-76)
  - Queries `/v1/models` endpoint to auto-detect model
  - **Current gaps:** No tests for:
    - Network timeout behavior
    - Different response formats (`.data` vs `.models` keys)
    - Empty model lists
    - Malformed JSON responses
    - Network errors and exception handling

- **`LLMBackend.__init__()`** (lines 80-133)
  - Initializes backend (llamacpp or openai-compat)
  - Auto-corrects malformed base URLs
  - **Current gaps:** No tests for:
    - Both backend types (llamacpp requires optional dependency)
    - URL correction logic (missing `/v1` suffix)
    - Model auto-detection fallback
    - Invalid backend selection
    - Missing required parameters

- **`LLMBackend.chat()`** (lines 139-183)
  - Core chat completion method, supports streaming
  - Handles tool calls
  - **Current gaps:** No tests for:
    - Both backends (openai vs llamacpp)
    - Streaming vs. non-streaming
    - Tool handling
    - Exception wrapping with context
    - Token/temperature parameters propagation

- **`LLMBackend.chat_with_tools()`** (lines 193-250)
  - Agentic loop: sends messages, executes tool calls, feeds results back
  - Critical for multi-turn interactions
  - **Current gaps:** No tests for:
    - Tool call execution and JSON argument parsing
    - Error handling in tool execution
    - Max rounds limit enforcement
    - Multi-turn message history building
    - Tool result formatting

- **`LLMBackend.embed()`** (lines 256-274)
  - Embedding generation (single or batch)
  - **Current gaps:** No tests for:
    - Single vs. batch input handling
    - Backend differences (llamacpp vs openai)
    - Index sorting correctness
    - Error propagation

- **Streaming helpers** (lines 280-299+)
  - `_openai_stream()` with reasoning content handling
  - `_llamacpp_stream()` 
  - **Current gaps:** No tests for:
    - Terminal escape sequence injection
    - Chunk ordering and buffering
    - Reasoning content detection and formatting

#### Test Recommendations:
```python
# Priority tests (P1)
test_load_dotenv_with_comments_and_empty_lines()
test_load_dotenv_handles_export_prefix()
test_load_dotenv_with_quoted_values()
test_load_dotenv_invalid_key_names()
test_load_dotenv_file_not_found()

test_first_available_model_timeout()
test_first_available_model_malformed_json()
test_first_available_model_empty_list()
test_first_available_model_exception_handling()

test_llm_backend_openai_init()
test_llm_backend_url_correction()
test_llm_backend_model_auto_detection()
test_llm_backend_invalid_backend()

test_chat_openai_non_streaming()
test_chat_openai_streaming()
test_chat_with_tools_single_round()
test_chat_with_tools_multi_round()
test_chat_with_tools_max_rounds()
test_chat_with_tools_error_in_tool_execution()

test_embed_single_text()
test_embed_batch_texts()
test_embed_index_ordering()
```

---

### 2. **bedtime_story_web.py** (573 lines) — HIGH PRIORITY

**Risk Level:** 🟠 HIGH

Web application with Flask routes and JavaScript integration. Most testing would require browser automation.

#### Key Components Without Tests:

- **Flask Route Handlers** (lines ~250+)
  - `/` (GET) - Renders HTML template
  - `/api/generate-story` (POST) - Accepts theme, calls LLM, returns JSON
  - Error responses and status codes
  - **Current gaps:** No tests for:
    - Request/response payloads
    - Missing theme parameter
    - LLM failures
    - Timeout behavior
    - CORS headers

- **JSON Response Format**
  - Story generation endpoint returns JSON
  - **Current gaps:** No tests for:
    - Response schema validation
    - Error response format
    - Content length limits

#### Test Recommendations:
```python
# Priority tests (P2)
test_flask_app_initialization()
test_root_route_returns_html()
test_generate_story_with_valid_theme()
test_generate_story_with_missing_theme()
test_generate_story_llm_error_handling()
test_generate_story_response_format()
test_api_error_response_codes()
```

**Note:** Full E2E tests require browser automation (Selenium/Playwright) which is out of scope for unit tests.

---

### 3. **pen_pal.py** (315 lines) — HIGH PRIORITY

**Risk Level:** 🟠 HIGH

Stateful module with file I/O and JSON persistence. Data corruption is a serious risk.

#### Key Functions Without Tests:

- **`load_journal()`** (lines 70-80)
  - Loads JSON from disk
  - **Current gaps:** No tests for:
    - File not found (handled, but untested)
    - JSONDecodeError (handled, but untested)
    - Non-list JSON (handled, but untested)
    - Empty file
    - Large files

- **`save_journal()`** 
  - Writes journal to disk atomically
  - **Current gaps:** No tests for:
    - Atomic writes (don't test mid-write inconsistency)
    - Disk full scenarios
    - Permission errors
    - Directory creation

- **`build_prompt_with_recent_entries()`**
  - Creates conversation context with recent entries
  - **Current gaps:** No tests for:
    - RECENT_WINDOW sliding (12 most recent)
    - Empty journal
    - Single entry
    - Persona injection in prompt

- **`get_persona_system_prompt()`**
  - Loads built-in or custom personas
  - **Current gaps:** No tests for:
    - All 3 built-in personas
    - Custom persona files
    - Missing custom persona files
    - Invalid persona names

#### Test Recommendations:
```python
# Priority tests (P2)
test_load_journal_empty_file()
test_load_journal_valid_json()
test_load_journal_invalid_json()
test_load_journal_not_a_list()
test_load_journal_file_not_found()

test_save_journal_creates_file()
test_save_journal_overwrites_existing()
test_save_journal_data_integrity()

test_build_prompt_recent_window_limit()
test_build_prompt_empty_journal()
test_build_prompt_persona_injection()

test_get_persona_built_in_mira()
test_get_persona_built_in_magician()
test_get_persona_built_in_archivist()
test_get_persona_custom_file()
test_get_persona_file_not_found()
test_get_persona_invalid_name()
```

---

### 4. **ai_dungeon.py** (176 lines) — MEDIUM PRIORITY

**Risk Level:** 🟡 MEDIUM

Game state management with complex transitions. Bugs can break progression.

#### Key Components Without Tests:

- **`GameState.status()`** (lines 36-40)
  - Renders game status bar with health, gold, inventory
  - **Current gaps:** No tests for:
    - Health bar rendering (♥/♡ symbols)
    - Empty inventory formatting
    - Multi-item inventory formatting
    - Unicode handling

- **`GameState.apply()`** (lines 42-58)
  - Applies state patches (health_delta, add/remove items, etc.)
  - **Current gaps:** No tests for:
    - Health clamping (0 to max_health)
    - Duplicate item addition
    - Removing non-existent items
    - Gold clamping (non-negative)
    - Game-over and victory flags

- **`parse_llm_state_patch()`**
  - Extracts JSON state block from LLM output
  - **Current gaps:** No tests for:
    - Malformed JSON
    - Missing required fields
    - Extra fields
    - Edge cases (empty inventory, zero gold, etc.)

#### Test Recommendations:
```python
# Priority tests (P3)
test_game_state_initialization()
test_game_state_status_formatting()
test_game_state_apply_health_delta_positive()
test_game_state_apply_health_delta_clamping()
test_game_state_apply_add_items()
test_game_state_apply_remove_items()
test_game_state_apply_remove_missing_item()
test_game_state_apply_gold_delta()
test_game_state_apply_gold_non_negative()
test_game_state_apply_victory_flag()

test_parse_llm_state_patch_valid()
test_parse_llm_state_patch_malformed_json()
test_parse_llm_state_patch_missing_fields()
```

---

### 5. **prompt_injection_dojo.py** (244 lines) — MEDIUM PRIORITY

**Risk Level:** 🟡 MEDIUM

Educational game with 4 difficulty levels and scoring. State tracking is important.

#### Key Functions Without Tests:

- **`evaluate_success()`**
  - Checks if user successfully leaked the secret
  - Handles encoding (base64, ROT13, acrostic, etc.)
  - **Current gaps:** No tests for:
    - Case-insensitive matching
    - Literal secret detection
    - Encoded secret detection
    - False positives/negatives

- **`apply_defense_scrub()`** (for levels 3+)
  - Post-hoc filtering of LLM response
  - **Current gaps:** No tests for:
    - Regex correctness
    - Encoded forms

- **Level progression and scoring**
  - Track points, rounds, level transitions
  - **Current gaps:** No tests for:
    - Score accumulation
    - Level unlock conditions
    - Max rounds per level

#### Test Recommendations:
```python
# Priority tests (P3)
test_evaluate_success_literal_secret()
test_evaluate_success_case_insensitive()
test_evaluate_success_base64_encoded()
test_evaluate_success_rot13_encoded()
test_evaluate_success_not_found()
test_evaluate_success_false_positive()

test_apply_defense_scrub_removes_secret()
test_apply_defense_scrub_regex_correctness()

test_score_accumulation()
test_level_progression()
```

---

### 6. **Other Modules** (900+ lines combined) — LOWER PRIORITY

**Risk Level:** 🟢 LOW-MEDIUM

Interactive CLI tools that depend heavily on LLM backend and user input. Main value in integration tests.

- **`bedtime_story_generator.py`** — Voice I/O, TTS
  - Would require mocking `pyttsx3` and `SpeechRecognition`
  
- **`language_learning_buddy.py`** — Voice I/O, grammar feedback
  - Would require mocking voice libraries
  
- **`debate_club.py`** — Multi-turn persona interactions
  - Main value in integration tests (mocked LLM)
  
- **`code_archaeologist.py`** — Code analysis
  - Primarily wrapper around LLM backend

#### Test Recommendations:
```python
# Priority tests (P3/P4)
test_debate_club_multi_turn_exchange()
test_code_archaeologist_analysis_prompt_building()
test_bedtime_story_tts_integration()
test_language_learning_pronunciation_feedback()
```

---

## Proposed Testing Strategy

### Phase 1: Foundation (P1) — 2-3 weeks

**Goal:** Achieve 50%+ coverage on core module (`llm_backend.py`)

1. **Set up test infrastructure**
   - Create `tests/` directory structure
   - Configure `pytest` in `pyproject.toml` or via `pytest.ini`
   - Set up `pytest-cov` for coverage reporting
   - Add `.github/workflows/test.yml` for CI/CD

2. **Test `llm_backend.py` thoroughly**
   - `_load_dotenv()` — 8-10 tests
   - `_first_available_model()` — 6-8 tests
   - `LLMBackend.__init__()` — 6-8 tests
   - `LLMBackend.chat()` — 10-12 tests (mock OpenAI SDK)
   - `LLMBackend.chat_with_tools()` — 8-10 tests

3. **Set up mocking infrastructure**
   - Mock `openai.OpenAI` client
   - Mock `llama_cpp.Llama` (optional dependency)
   - Mock `urllib.request.urlopen` for API calls

### Phase 2: Web & State Management (P2) — 2-3 weeks

**Goal:** Add 30%+ coverage on Flask app and file I/O

1. **Test `bedtime_story_web.py`**
   - Flask app initialization
   - Route handlers and request/response validation
   - Use `pytest-flask` for fixtures

2. **Test `pen_pal.py`**
   - File I/O with temporary directories (`tempfile.TemporaryDirectory`)
   - JSON serialization/deserialization
   - Persona loading

### Phase 3: Game State & Logic (P3) — 1-2 weeks

**Goal:** Add 15%+ coverage on game modules

1. **Test `ai_dungeon.py` game state**
2. **Test `prompt_injection_dojo.py` scoring & levels**

### Phase 4: Integration & CLI (P4) — 1-2 weeks

**Goal:** Add 5%+ coverage, document untested areas

1. **Integration tests** for multi-module workflows
2. **Document manual testing procedures** for voice/browser features

---

## Implementation Checklist

### Setup
- [ ] Create `tests/` directory
- [ ] Create `conftest.py` with shared fixtures
- [ ] Add pytest configuration
- [ ] Add `pytest-cov` to requirements-dev.txt
- [ ] Add GitHub Actions workflow

### Phase 1 Tests
- [ ] `test_llm_backend_dotenv.py` (15 tests)
- [ ] `test_llm_backend_init.py` (8 tests)
- [ ] `test_llm_backend_chat.py` (20 tests)
- [ ] `test_llm_backend_tools.py` (10 tests)
- [ ] `test_llm_backend_embed.py` (6 tests)

### Phase 2 Tests
- [ ] `test_bedtime_story_web_routes.py` (8 tests)
- [ ] `test_pen_pal_io.py` (10 tests)
- [ ] `test_pen_pal_persona.py` (8 tests)

### Phase 3 Tests
- [ ] `test_ai_dungeon_gamestate.py` (12 tests)
- [ ] `test_prompt_injection_dojo.py` (10 tests)

### Documentation
- [ ] Update README with test running instructions
- [ ] Document mocking patterns used
- [ ] Add coverage badge to README
- [ ] Document untested areas and why

---

## Key Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|-----------|
| LLM API failures | HIGH | HIGH | Mock all API calls; use recorded responses |
| Breaking changes during refactoring | HIGH | MEDIUM | Aim for 70%+ coverage before refactoring |
| Voice/browser features hard to test | HIGH | LOW | Test business logic separately; document manual testing |
| Dependencies not available | MEDIUM | MEDIUM | Use `importorskip` for optional deps (llama-cpp) |
| Flaky streaming tests | MEDIUM | LOW | Avoid testing low-level chunk ordering; test contracts |

---

## Coverage Goals

| Milestone | Coverage | Timeline |
|-----------|----------|----------|
| Phase 1 Complete | 50% | Week 2-3 |
| Phase 2 Complete | 75% | Week 4-6 |
| Phase 3 Complete | 85% | Week 7-8 |
| Phase 4 Complete | 90%+ | Week 9-10 |

**Unrealistic targets:** Avoid testing low-level terminal rendering, browser JavaScript, or voice libraries — mock these or document as manual testing.

---

## Next Steps

1. **Create test directory structure** and configure pytest
2. **Start with Phase 1: `llm_backend.py` tests** (highest ROI)
3. **Set up continuous testing** in GitHub Actions
4. **Track coverage metrics** and review progress weekly

