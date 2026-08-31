# Local Voice Assistant

A free, locally-running voice assistant: speech in/out, NLP understanding via
a local LLM, web search, PDF writing, and basic code generation. No API keys,
no monthly cost.

## What it actually does

| Feature | How | Cost |
|---|---|---|
| Speech recognition | Google's free STT endpoint (needs internet, no key) | Free |
| Text-to-speech | `pyttsx3` (fully offline) | Free |
| Understanding / chat | Local LLM via **Ollama** | Free |
| Web search | `ddgs` (DuckDuckGo, no key) | Free |
| PDF writing | `fpdf2` (fully offline) | Free |
| Code generation | Local coder LLM via Ollama | Free |

## Setup

### 1. Install Ollama (the local LLM engine)
Download from **https://ollama.com** and install it. Then in a terminal:

```
ollama pull llama3.2:3b
ollama pull qwen2.5-coder:7b
```

Leave Ollama running in the background (it auto-starts a local server at
`http://localhost:11434`).

> **Hardware note:** `llama3.2:3b` runs on most laptops (~4-6GB RAM).
> `qwen2.5-coder:7b` wants ~8GB+ RAM/VRAM for smooth responses. If your
> machine struggles, swap `CODE_MODEL` in `config.py` for a smaller model,
> e.g. `qwen2.5-coder:1.5b`.

### 2. Install Python dependencies

```
pip install -r requirements.txt
```

On Windows, if `pyaudio` fails to install via pip, use:
```
pip install pipwin
pipwin install pyaudio
```

### 3. Run it

```
python main.py
```

Say **"assistant"** before any command, e.g.:
- "assistant what's the weather like in Hyderabad" → web search
- "assistant write a python script that renames files in a folder" → code generation, saved to `generated_projects/`
- "assistant write a summary of climate change to a pdf" → PDF, saved to `outputs/`
- "assistant what time is it" → quick system action
- "assistant tell me a joke"
- Say "exit", "stop listening", or "goodbye" to quit.

## Project structure

```
voice_assistant/
├── main.py              # main loop: listen -> classify intent -> route -> speak
├── config.py             # all tunable settings in one place
├── requirements.txt
└── modules/
    ├── speech.py          # sptext() / speechtx()
    ├── llm.py             # ask_llm(), ask_coder(), classify_intent()
    ├── search.py           # web_search(), summarize_search()
    ├── pdf_writer.py        # write_pdf()
    └── code_builder.py       # build_project()
```

## Known limitations (read this before you expect ChatGPT-level results)

- **Code generation is single-file, best-effort.** It writes a script based
  on your request but doesn't test, debug, or architect multi-file projects
  on its own. Review and run what it generates.
- **Small local models are noticeably weaker** than hosted frontier models
  (Claude, GPT-4-class, etc.) at reasoning and following complex instructions.
  You're trading capability for zero cost and full local control.
- **Speech recognition needs internet** (it uses Google's free endpoint).
  If you want fully offline STT too, swap `speech.py`'s recognizer for the
  `vosk` library — more setup, but zero internet dependency.
- **Web search** depends on DuckDuckGo's public site structure; if they
  change it, `ddgs` may need updating (`pip install -U ddgs`).

## Extending it

To add a new "system" command (like opening a specific app), just add a
branch inside the `intent == "system"` block in `main.py`. To add a
completely new capability (e.g. weather via a free API), create a new file
in `modules/`, then route to it from `handle_command()` in `main.py`.
