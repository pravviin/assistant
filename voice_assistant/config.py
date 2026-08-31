"""
Central configuration for the local voice assistant.
Change values here instead of hunting through the codebase.
"""

# ---- Speech ----
SPEECH_RATE = 150
VOICE_INDEX = 0          # 0 = usually male, 1 = usually female (on Windows/pyttsx3)
WAKE_WORD = "assistant"  # say this before a command, e.g. "assistant what time is it"
LISTEN_TIMEOUT = 5       # seconds to wait for speech to start
PHRASE_TIME_LIMIT = 8    # max seconds for one phrase
MAX_RETRIES = 2

# ---- Local LLM (Ollama) ----
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"
GENERAL_MODEL = "llama3.2:3b"       # general conversation / intent understanding
CODE_MODEL = "qwen2.5-coder:7b"     # code generation

# ---- Output folders ----
OUTPUT_DIR = "outputs"
PROJECTS_DIR = "generated_projects"

# ---- Logging ----
LOG_FILE = "assistant.log"
