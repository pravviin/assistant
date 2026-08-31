"""
Talks to a locally running Ollama instance -- no API key, no internet required
once the model is pulled.

Install: https://ollama.com
Then in a terminal:
    ollama pull llama3.2:3b
    ollama pull qwen2.5-coder:7b

This module exposes:
    ask_llm(prompt)          -> plain text answer, general model
    ask_coder(prompt)        -> plain text answer, code-specialised model
    classify_intent(command) -> one of: "search", "code", "pdf", "chat", "system"
"""

import logging
import requests

from config import OLLAMA_URL, GENERAL_MODEL, CODE_MODEL

INTENT_LABELS = ["search", "code", "pdf", "chat", "system"]


def _generate(prompt: str, model: str, system: str = None) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
    }
    if system:
        payload["system"] = system

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.exceptions.ConnectionError:
        logging.error("Could not connect to Ollama. Is it running? (ollama serve)")
        return "[Error: local LLM is not running. Start Ollama and try again.]"
    except Exception as e:
        logging.error(f"LLM call failed: {e}")
        return f"[Error talking to local LLM: {e}]"


def ask_llm(prompt: str) -> str:
    """General-purpose question answering / conversation."""
    return _generate(prompt, model=GENERAL_MODEL)


def ask_coder(prompt: str) -> str:
    """Code generation -- uses the coder-specialised model."""
    system = (
        "You are a coding assistant. Reply with clean, working code only. "
        "Add brief comments where genuinely useful. Do not include markdown "
        "code fences in your reply -- just raw code."
    )
    return _generate(prompt, model=CODE_MODEL, system=system)


def classify_intent(command: str) -> str:
    """
    Ask the local LLM to classify what the user wants, so the assistant can
    route to the right module. Falls back to 'chat' if anything goes wrong.
    """
    system = (
        "Classify the user's request into exactly one word from this list: "
        f"{', '.join(INTENT_LABELS)}. "
        "search = they want information looked up on the web. "
        "code = they want a program, script, or project written. "
        "pdf = they want something written to a PDF/document. "
        "system = they want to open an app/website or a simple utility action. "
        "chat = anything else / general conversation. "
        "Reply with only the single label word, nothing else."
    )
    result = _generate(command, model=GENERAL_MODEL, system=system).lower().strip()
    for label in INTENT_LABELS:
        if label in result:
            return label
    return "chat"
