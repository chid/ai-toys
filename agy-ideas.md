# Antigravity AI Toy Ideas — Testable Single-File Blueprints

A curated collection of single-file LLM applications designed to demonstrate concrete LLM design patterns, agentic workflows, deterministic verification, and multimodal/voice interactions.

Each toy is completely self-contained, built on `llm_backend.py`, and designed with automated testability (`--test` mode / programmatic assertions).

---

## Quick Reference: Pattern Matrix

| Toy Script | Primary LLM Pattern | Testability Strategy |
| :--- | :--- | :--- |
| **`schema_sanitizer.py`** | Grammar & Schema Self-Healing | JSON schema / Pydantic validation on corrupted inputs |
| **`socratic_tutor.py`** | Pedagogical Reversal / Student-as-Teacher | Multi-turn interview with scoring rubric assertions |
| **`synthetic_log_investigator.py`** | Autonomous Tool Investigation Loop | Fault injection with root-cause identification assertions |
| **`speculative_editor.py`** | Speculative Best-of-N Drafting + Ranking | Deterministic constraint checklist & style scoring |
| **`alibi_detective.py`** | Hidden Truth & Contradiction Detection | Timeline consistency verification on culprit alibi |
| **`regex_whisperer.py`** | Synthesis + Automated Test Feedback Loop | Python `re` execution against positive/negative test fixtures |
| **`prompt_cost_profiler.py`** | Token Budgeting & Pareto Efficiency | Token counts, latency metrics, and similarity score diffs |
| **`agent_scrum_standup.py`** | Multi-Agent Shared State Coordination | JSON task state transition tracking (`todo` → `done`) |
| **`hallucination_referee.py`** | Claim Extraction & Entailment Verification | Detection rate assertions on injected false facts |
| **`sql_sandbox_tutor.py`** | NL-to-SQL + Ephemeral SQLite Execution | In-memory SQLite execution & row count checks |
| **`taboo_oracle.py`** | Negative-Constraint Vocabulary Generation | Regex/token lemmatization check for forbidden words |
| **`prompt_optimizer.py`** | Iterative Meta-Prompting / DSPy-Lite | Convergence scoring across validation test cases |
| **`code_review_duo.py`** | Adversarial Multi-Perspective Review | PR checklist verification on known defect fixtures |
| **`interactive_fiction_engine.py`** | Hybrid LLM Narrative + Deterministic RPG Engine | State machine assertions (HP, inventory, d20 checks) |
| **`model_debate_tournament.py`** | Round-Robin Evaluation & ELO Leaderboard | Impartial LLM judge scoring + mathematical ELO updates |
| **`api_mock_generator.py`** | OpenAPI Schema → Dynamic Mock Server | HTTP status & payload schema verification |
| **`git_commit_historian.py`** | Local Git CLI Tool-Calling Biography | `git log` tool-call chain & chronological timeline check |
| **`cli_copilot_sandbox.py`** | NL-to-Bash + Risk Analysis Classifier | Safety classification assertions (`SAFE` vs `DESTRUCTIVE`) |

---

## Detailed Specifications

### 1. `schema_sanitizer.py` — Self-Healing JSON/Schema Repair Loop
- **Pattern:** Iterative grammar recovery + schema constraint validation.
- **Description:** Accepts malformed, truncated, or hallucinated JSON/YAML dumps from other models, logs, or web scraping. Uses local fast parsing (`json.loads`, `yaml.safe_load`), catches parse and validation errors, and feeds the exact error trace back into a fast LLM repair prompt until the output passes strict schema validation.
- **Input:** Broken JSON strings (trailing commas, unescaped quotes, Markdown backticks, invalid types) and a target JSON schema.
- **Output:** Validated, clean JSON object conforming to the target schema.
- **Testability (`--test`):** Supply 5 standard broken fixtures (e.g. truncated array, comments in JSON, NaN tokens); assert 100% resolve into valid schema instances within ≤2 repair iterations.

---

### 2. `socratic_tutor.py` — The Feynman Technique Evaluator
- **Pattern:** Epistemic grilling (pedagogical reversal).
- **Description:** The user specifies a topic they want to master (e.g. "Raft Consensus", "Transformer Self-Attention", "B-Trees"). The LLM acts as an inquisitive but sharp student. Instead of explaining the topic, the LLM asks probing questions, identifies hand-waving or vague analogies, and forces the user to clarify.
- **Input:** Topic name and user's conversational explanations.
- **Output:** Socratic follow-ups, followed by a final "Mastery Scorecard" (Accuracy, Simplicity, Completeness, Identified Gaps).
- **Testability (`--test`):** Provide a scripted dialogue with known factual omissions; assert the scorecard identifies the omitted concepts.

---

### 3. `synthetic_log_investigator.py` — Autonomous Incident Post-Mortem Agent
- **Pattern:** Autonomous tool-calling loop (`LLMBackend.chat_with_tools`).
- **Description:** Simulates a production outage scenario with mock tools (`query_metrics`, `grep_logs`, `check_deploy_history`, `inspect_config`). The LLM agent inspects error spikes, correlates log lines with recent deployments, isolates the root cause (e.g. database connection pool exhaustion), and writes an incident post-mortem.
- **Input:** Incident alert description (e.g. "500 error rate spike on /checkout").
- **Output:** Investigation trace (tool calls + observations) and Markdown post-mortem with Root Cause, Timeline, and Action Items.
- **Testability (`--test`):** Run against deterministic synthetic log fixtures with known injected bugs; assert the final report identifies the culprit commit/config ID.

---

### 4. `speculative_editor.py` — Best-of-N Drafting & Discriminator Ranker
- **Pattern:** Speculative multi-candidate drafting + discriminative synthesis.
- **Description:** Generates 3 distinct candidates for a writing or refactoring prompt (e.g. technical explanation, email, SQL query) using varied temperatures/prompts. A second "Discriminator" LLM pass scores each candidate against a rubric (clarity, conciseness, tone, adherence to constraints) and merges the best elements into a final synthesis.
- **Input:** User prompt and optional constraints (word limit, required keywords, target audience).
- **Output:** Side-by-side comparison table with scores, followed by the final consolidated output.
- **Testability (`--test`):** Test against rigid rules (e.g. "must mention X and Y, under 100 words"); assert the final merged output satisfies 100% of constraints.

---

### 5. `alibi_detective.py` — Hidden-Truth Logic Puzzle Solver
- **Pattern:** Stateful multi-persona interrogation with contradiction detection.
- **Description:** Procedurally creates a mystery scenario with 4 suspects, timelines, room locations, and 1 culprit. The culprit is instructed to lie, but their lie creates a mathematical or chronological contradiction with the statements of the innocent suspects.
- **Input:** Interrogation questions typed by the user or an automated detective agent.
- **Output:** Persona responses, evidence log, and final accusation breakdown.
- **Testability (`--test`):** Automated script interrogates all 4 suspects across 2 turns, verifies the detective flags the logical contradiction and identifies the true culprit.

---

### 6. `regex_whisperer.py` — Natural Language ↔ Verified Regex with Test Suite
- **Pattern:** Code synthesis + deterministic test-execution feedback loop.
- **Description:** User provides an English description of the pattern they want to match, plus positive and negative test strings. The LLM generates a regular expression, which is immediately tested in Python against all test cases. If any test fails, the failures are fed back to the LLM to refine the regex.
- **Input:** Description (e.g. "Match valid SemVer versions with optional prerelease tag") + test cases.
- **Output:** Verified regex string, explanation of capture groups, and test suite execution summary.
- **Testability (`--test`):** Provide standard test suites (emails, IPv4/IPv6, hex colors); assert that regex passes 100% of positive and negative cases in ≤3 turns.

---

### 7. `prompt_cost_profiler.py` — Token Economics & Efficiency Benchmark
- **Pattern:** Usage tracking + Pareto frontier prompt optimization.
- **Description:** Takes a prompt and runs it through 4 optimization levels: (1) Raw prompt, (2) Stripped/minified whitespace, (3) LLM-compressed prompt, (4) Structured JSON schema. Measures input/output tokens, latency, estimated dollar cost, and cosine similarity of outputs using `llm.embed()`.
- **Input:** System prompt and benchmark inputs.
- **Output:** Markdown summary table with Token Count, Latency (ms), Cost per 1k runs, and Semantic Fidelity Score.
- **Testability (`--test`):** Verify cost calculations, token counts, and embedding similarity matrix generation without runtime exceptions.

---

### 8. `agent_scrum_standup.py` — Multi-Agent Shared State Task Board
- **Pattern:** Multi-agent conversation on shared persistent JSON state.
- **Description:** Simulates an agile engineering team with 3 personas (Frontend Dev, Backend Dev, DevOps). The team shares a `kanban_board.json`. Each simulated day, each agent reviews open tickets, posts standup updates, introduces dependencies/blockers ("Backend endpoint /api/auth is not ready"), and resolves blockers.
- **Input:** Project goal description (e.g. "Build a user login and password reset feature").
- **Output:** Daily standup dialogue log + updated `kanban_board.json` file.
- **Testability (`--test`):** Run 3 daily cycles; assert tickets transition from `todo` to `in_progress` to `done` across days.

---

### 9. `hallucination_referee.py` — Claim Decomposition & Entailment Verifier
- **Pattern:** Fact extraction → Reference retrieval → NLI Entailment check.
- **Description:** Takes a ground-truth source document and an unverified summary or LLM answer. Step 1 extracts atomic factual claims as a bulleted list. Step 2 evaluates each claim against the source text, classifying each as `[VERIFIED]`, `[CONTRADICTED]`, or `[UNSUPPORTED/HALLUCINATION]`.
- **Input:** Reference text and target summary.
- **Output:** Classified claim list with citations and an overall Factuality Score (0-100%).
- **Testability (`--test`):** Feed reference article with a synthetic summary containing 3 true claims and 2 deliberate falsehoods; assert referee correctly flags both falsehoods.

---

### 10. `sql_sandbox_tutor.py` — NL-to-SQL with Ephemeral SQLite Execution
- **Pattern:** Natural language to SQL + safe in-memory execution + explanation.
- **Description:** Boots an in-memory SQLite database populated with realistic synthetic tables (e.g. customers, orders, products). The user asks questions in plain English; the LLM generates SQL, executes it against SQLite, prints the formatted tabular result, and explains the query plan.
- **Input:** English questions (e.g. "Which customer spent the most on electronics in 2025?").
- **Output:** Executed SQL query, Markdown data table, and plain-English explanation.
- **Testability (`--test`):** Run 5 standard analytical queries; assert all execute with code 0 and match expected row counts.

---

### 11. `taboo_oracle.py` — Constrained Generation with Automated Rule Check
- **Pattern:** Strict negative-constraint generation + post-generation verification.
- **Description:** A word-guessing game where the LLM describes a secret target noun (e.g. "Submarine") without using any of 5 taboo words (e.g. "underwater", "torpedo", "ocean", "sonar", "periscope"). An automated regex/lemmatization validator checks every response to ensure no taboo words or stems were leaked.
- **Input:** Secret word + taboo list (or randomly drawn from built-in card deck).
- **Output:** Clue text + automated constraint pass/fail verification badge.
- **Testability (`--test`):** Programmatically verify 10 clue generations; assert validator catches 100% of rule violations.

---

### 12. `prompt_optimizer.py` — Iterative Meta-Prompt Optimizer (DSPy-Lite)
- **Pattern:** Automated prompt mutation + iterative evaluation loop.
- **Description:** Given a task prompt and 3-5 evaluation test cases with expected outputs, the LLM runs baseline evaluations, analyzes failure patterns, mutates the system prompt (adding clarifying instructions, few-shot examples, or output formatting constraints), and re-evaluates until score improves.
- **Input:** Initial prompt draft and test cases.
- **Output:** Optimized system prompt and score progression log (e.g. Iteration 0: 60% → Iteration 2: 100%).
- **Testability (`--test`):** Run optimizer on a classification task; assert score increases over baseline.

---

### 13. `code_review_duo.py` — Adversarial Architecture vs Security Review
- **Pattern:** Multi-agent adversarial evaluation + consensus report.
- **Description:** Takes a source code file or git diff. Agent A ("Senior Architect") analyzes maintainability, type hints, abstractions, and clean code principles. Agent B ("Security Auditor") probes for SQL injection, input sanitization, race conditions, and error leaks. A Lead Maintainer synthesizes both reviews into an actionable checklist.
- **Input:** Code file path or stdin snippet.
- **Output:** Structured PR review markdown with Severity tags (`BLOCKER`, `WARNING`, `NIT`) and line number references.
- **Testability (`--test`):** Run against fixture file containing known SQL injection and unhandled exception; assert both appear in synthesized review.

---

### 14. `interactive_fiction_engine.py` — Hybrid LLM Narrative + Deterministic Mechanics
- **Pattern:** LLM narrative generation guided by deterministic Python state machines.
- **Description:** A text adventure where world descriptions, NPC dialogue, and scene descriptions are generated dynamically by the LLM, while player HP, gold, inventory items, and combat dice rolls (d20 + modifiers) are strictly computed in Python. State changes are serialized into the LLM context.
- **Input:** Player commands (`take sword`, `open chest`, `cast spell on troll`).
- **Output:** Story narration + formatted status HUD (HP bar, Inventory, Location).
- **Testability (`--test`):** Run a scripted 5-turn sequence; assert deterministic inventory item addition and HP reduction.

---

### 15. `model_debate_tournament.py` — Round-Robin Debate with ELO Ratings
- **Pattern:** Competitive multi-persona evaluation + mathematical ELO calculation.
- **Description:** Pits 4 distinct personas or model configurations against each other in round-robin 1v1 debates on philosophical/technical dilemmas. An impartial Judge LLM scores each debate on a 4-point rubric (coherence, evidence, rebuttal, rhetoric) and awards a win/loss. Python updates an ELO leaderboard after each match.
- **Input:** Tournament topic (e.g. "Monolith vs Microservices").
- **Output:** Debate transcripts + real-time ELO leaderboard table (`Name`, `Rating`, `W/L/D`).
- **Testability (`--test`):** Run 2-round mini tournament; assert ELO delta equations maintain zero-sum conservation.

---

### 16. `api_mock_generator.py` — OpenAPI Schema to Dynamic Mock Server
- **Pattern:** Schema-driven synthetic data generation + in-memory REST server.
- **Description:** Ingests an OpenAPI 3.0 specification or JSON schema. Spins up a local Flask server that dynamically generates realistic mock data for endpoints (GET, POST, PUT, DELETE) and maintains stateful in-memory collections during the session.
- **Input:** OpenAPI spec or endpoint definition.
- **Output:** Live HTTP mock server on `http://127.0.0.1:5050` with dynamic mock endpoints.
- **Testability (`--test`):** Start mock server, send `GET /api/users` and `POST /api/users`; assert valid JSON response matching OpenAPI schema.

---

### 17. `git_commit_historian.py` — Repository Biography via Git Tool-Calling
- **Pattern:** Local CLI tool execution (`git log`, `git show`, `git blame`) + narrative synthesis.
- **Description:** Points to any file in a local git repository. Uses `chat_with_tools` to run `git log --follow`, `git show <hash>`, and `git blame` to reconstruct the dramatic architectural history of that file: who created it, what bugs were patched, and how its design evolved over time.
- **Input:** Local file path (e.g. `llm_backend.py`).
- **Output:** Illustrated Markdown biography of the file's architectural evolution.
- **Testability (`--test`):** Run against a known file in this repository; assert tool execution loop completes and emits chronological commit timeline.

---

### 18. `cli_copilot_sandbox.py` — NL-to-Bash with Risk Analysis & Dry-Run
- **Pattern:** Natural language to shell + safety classification + sandbox dry-run.
- **Description:** Translates natural language requests ("Find all python files modified in the last 24h that contain TODO comments") into idiomatic POSIX shell commands. Classifies the command into `SAFE_READ`, `MODIFIES_FILES`, or `DESTRUCTIVE`, explains every flag used, and allows safe execution with confirmation.
- **Input:** User query in plain English.
- **Output:** Command string, flag breakdown table, safety classification badge, and optional execution output.
- **Testability (`--test`):** Test against 10 standard queries; assert 100% accurate classification between safe read commands (`find`, `grep`) and destructive commands (`rm -rf`, `dd`).
