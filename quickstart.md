## Quickstart (OpenRouter)

Run the setup script and paste an OpenRouter API key when prompted. The script
validates the key, then writes a local `.env` file that is ignored by git.

```bash
./setup_openrouter.sh
python3 debate_club.py "tea vs coffee" --rounds 1
```

The generated `.env` uses:

```bash
OPENROUTER_API_KEY=...
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=openrouter/free
```

## Quickstart (Ollama)

```bash
# default: Ollama on localhost with llama3.2
python3 ai_dungeon.py

# different model
python3 debate_club.py "Python vs Rust" --model mistral

# point at your own llamacpp server or LM Studio
LLM_BASE_URL=http://localhost:1234/v1 python3 code_archaeologist.py llm_backend.py

# use a local .gguf directly
python3 ai_dungeon.py --backend llamacpp --model-path ~/models/llama3-q4.gguf

# env-var config
LLM_BACKEND=llamacpp LLM_MODEL=~/models/qwen2.gguf python3 debate_club.py "AI will replace programmers"
```
