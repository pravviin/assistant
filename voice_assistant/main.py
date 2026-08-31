"""
Local, free voice assistant.

Pipeline:
    mic -> sptext() -> wake word check -> classify_intent() via local LLM
         -> route to: web search / code builder / pdf writer / general chat
         -> speechtx() speaks the result back

Requirements:
    - Ollama running locally (https://ollama.com) with models pulled:
        ollama pull llama3.2:3b
        ollama pull qwen2.5-coder:7b
    - pip install -r requirements.txt

Run:
    python main.py
"""

import logging

from config import WAKE_WORD, LOG_FILE
from modules.speech import speechtx, sptext
from modules.llm import ask_llm, ask_coder, classify_intent
from modules.search import summarize_search
from modules.pdf_writer import write_pdf
from modules.code_builder import build_project

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

EXIT_WORDS = ["exit", "quit", "stop listening", "goodbye", "shut down"]


def handle_command(command: str) -> None:
    """Classify intent and route to the right handler."""
    intent = classify_intent(command)
    print(f"[intent: {intent}]")
    logging.info(f"Command: '{command}' -> intent: {intent}")

    if intent == "search":
        answer = summarize_search(command, ask_llm)
        speechtx(answer)

    elif intent == "code":
        speechtx("Give me a moment, writing that code now.")
        path = build_project(command, ask_coder)
        if path.startswith("[Error"):
            speechtx(path)
        else:
            speechtx(f"Done. I saved the code to {path}")

    elif intent == "pdf":
        speechtx("Working on that document now.")
        # Ask the LLM to draft the content, then write it to a PDF
        content = ask_llm(f"Write the following as a well-structured document:\n{command}")
        path = write_pdf(content)
        if path.startswith("[Error"):
            speechtx(path)
        else:
            speechtx(f"Done. I saved the document to {path}")

    elif intent == "system":
        # Simple built-in utility actions -- extend this dict as needed
        import webbrowser
        import datetime

        if "google" in command:
            speechtx("Opening Google")
            webbrowser.open("https://google.com")
        elif "youtube" in command:
            speechtx("Opening YouTube")
            webbrowser.open("https://youtube.com")
        elif "time" in command:
            now = datetime.datetime.now().strftime("%I:%M %p")
            speechtx(f"The time is {now}")
        elif "date" in command:
            today = datetime.datetime.now().strftime("%A, %B %d, %Y")
            speechtx(f"Today is {today}")
        else:
            speechtx("I understood that as a system action but don't have that one set up yet.")

    else:  # chat
        answer = ask_llm(command)
        speechtx(answer)


def run_assistant():
    speechtx("Assistant activated. Say my name before a command.")
    while True:
        command = sptext()

        if command == "error":
            continue

        if any(word in command for word in EXIT_WORDS):
            speechtx("Goodbye!")
            break

        if WAKE_WORD in command:
            command = command.replace(WAKE_WORD, "").strip()
            if not command:
                speechtx("Yes?")
                continue
            handle_command(command)
        else:
            print("(ignored - wake word not detected)")


if __name__ == "__main__":
    run_assistant()
