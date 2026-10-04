# Toy Ideas

Candidate single-file toys for this repo. Each demonstrates a distinct LLM
usage pattern beyond what `ai_dungeon.py`, `code_archaeologist.py`, and
`debate_club.py` already cover.

## Implemented in Repo
- `ai_dungeon.py` — Interactive choose-your-own-adventure with rolling context.
- `debate_club.py` — Two contrasting personas debating a topic across rounds.
- `prompt_injection_dojo.py` — Progressive red-team sandbox with escalating defenses.
- `code_archaeologist.py` — Source code analysis in the style of an ancient excavation.
- `pen_pal.py` — Stateful correspondence with persistent long-horizon file memory.
- `bedtime_story_generator.py` — Microphone STT input → LLM generation → TTS audio narration.
- `bedtime_story_web.py` — Flask web application utilizing browser Web Speech API.
- `language_learning_buddy.py` — Voice practice with pronunciation corrections and spoken feedback.

## Multi-agent & Simulation
- **mystery_party.py** — Whodunit. LLM seeds 6 suspects with motives, alibis,
  and one secret killer; you interrogate any of them. Each suspect has its own
  message history; the killer is instructed to lie. *Pattern: per-agent memory,
  hidden ground truth.*
- **council.py** — User poses a dilemma; five archetypes (Warrior, Sage,
  Trickster, Healer, Merchant) each give counsel, then a Moderator persona
  synthesizes. *Pattern: fan-out + reduce.*
- **standup.py** — Three engineer personas (jaded senior, eager intern,
  ex-FAANG cynic) give a standup on a project you describe, with conflicting
  blockers. *Pattern: contrasting voices on shared state.*
- **model_court.py** — User or scenario submits a claim/crime; Prosecutor argues
  against it, Defense argues for it, and a Judge agent scores evidence quality,
  identifies logical fallacies, and delivers a verdict. *Pattern: adversarial multi-agent debate with structured rubric scoring.*
- **pitch_tank.py** — Pitch a product or startup to three distinct investor personas
  (hyper-growth VC, cynical bootstrapper, ethical tech advocate) who cross-examine and
  compete with term sheets. *Pattern: concurrent agent interrogation + negotiation.*

## Structured Output & Data Pipelines
- **receipt_parser.py** — Paste messy receipt, invoice, or bank statement dumps;
  LLM extracts merchant, dates, line items, taxes, totals, and confidence notes
  as validated JSON. *Pattern: structured extraction + schema validation.*
- **context_compressor.py** — Paste a long chat, log, or document; produces a
  compact structured "memory capsule" containing facts, decisions, open questions,
  and next actions for downstream context reuse. *Pattern: semantic compression for context optimization.*
- **flashcard_forge.py** — Paste raw notes, articles, or transcripts; LLM emits
  Anki-ready Q/A cards, cloze deletions, and an interactive self-test quiz.
  *Pattern: structured data transformation + interactive quiz loop.*

## Developer & Coding Companions
- **bug_bisector.py** — User describes a bug and pastes snippets/logs; LLM maintains
  an explicit hypothesis matrix and asks one diagnostic question at a time to
  isolate the root cause. *Pattern: stateful Socratic troubleshooting loop.*
- **rubber_duck.py** — Interactive coding duck that refuses to solve immediately;
  it asks narrowing questions, provides hints, and only reveals the full solution if
  the user enters `/solve`. *Pattern: constrained tutoring conversation.*
- **code_roaster.py** — Companion to `code_archaeologist.py`. Brutally funny
  senior dev roasts your code, with genuine engineering critique buried inside the burns.
  *Pattern: single-pass with strong persona.*
- **commit_poet.py** — Analyzes staged `git diff` output and generates Conventional
  Commits, release notes, and humorous haikus summarizing code changes.
  *Pattern: diff analysis + structured formatting.*

## Vision & Multimodal
- **image_caption_duel.py** — Given an image (URL/base64), one persona describes
  only verifiable visible facts while another infers narrative context, and an epistemic
  referee separates observation from hallucination/speculation. *Pattern: multimodal vision + calibration.*
- **ui_wireframe_to_code.py** — Input an image of a UI wireframe/sketch; LLM outputs
  clean, responsive HTML/Tailwind CSS markup. *Pattern: vision-to-code synthesis.*

## Tool-calling & Agentic
- **wiki_sleuth.py** — Reverse 20-questions. You pick any noun; an LLM
  detective has to guess it. The detective alternates between asking you
  yes/no questions and calling `wiki_search(query)` / `wiki_summary(title)`
  tools (Wikipedia REST API, no auth, stdlib `urllib`) to research
  candidates. Each turn may chain multiple tool calls before the next
  user-visible question. *Pattern: agentic tool-use loop via `LLMBackend.chat_with_tools()`.*
- **git_historian.py** — Inspects a local repository using `git` CLI tools via tool-calling
  to reconstruct the dramatic architectural biography of a file or module over time.
  *Pattern: dynamic local tool execution.*

## Efficiency & Benchmarking
- **token_spend_trainer.py** — Runs identical prompts across short/medium/long settings
  or different models, measuring token usage, latency, cost estimates, and answer quality.
  *Pattern: usage tracking + prompt efficiency benchmarking.*

## Interactive Games & Creative
- **cipher_school.py** — LLM presents a classical cipher and ciphertext; you
  guess; it grades and walks through the cryptanalysis.
  *Pattern: tutor loop with verifiable answers.*
- **taboo_oracle.py** — Classic word-guessing game with forbidden words. The LLM must describe
  a target secret word without using any forbidden related terms, validating constraints on every turn.
  *Pattern: strict vocabulary constraint generation.*
- **yes_and.py** — Strict improv partner: never negates, always escalates.
  You feed one line; it builds the scene until you say "blackout".
  *Pattern: rule-bound free-form generation.*
- **time_tutor.py** — Ask any question; answered by a tutor from a chosen era
  (1450 monk, 1880 telegraphist, 2150 AI-rights activist), constrained to that
  era's knowledge. *Pattern: constraint-via-persona.*
- **vibe_translator.py** — Translate text across registers (corporate ↔ pirate
  ↔ Shakespearean ↔ Gen-Z) with optional multi-hop chains.
  *Pattern: pipelining LLM calls.*

## Cross-references with TODO.md backend features
- `dream_journal.py` → embeddings
- `mystery_party.py`, `model_court.py`, `pitch_tank.py` → `Conversation` wrapper / multi-agent
- `receipt_parser.py`, `context_compressor.py`, `flashcard_forge.py` → structured `response_format` output
- `image_caption_duel.py`, `ui_wireframe_to_code.py` → vision support
- `token_spend_trainer.py` → token budget tracking
- `vibe_translator.py`, `council.py` → async fan-out (`achat`)
- `wiki_sleuth.py`, `git_historian.py` → agentic tool-calling (`chat_with_tools`)

