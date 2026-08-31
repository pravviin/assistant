"""
Speech in / speech out.

sptext()   -> listens on the mic, returns recognized text (lowercase) or "error"
speechtx() -> speaks the given text out loud

Uses Google's free speech recognition endpoint (needs internet, but no API key).
If you want fully offline recognition instead, swap this module's recognizer
for `vosk` later -- see the README for notes on that.
"""

import logging
import pyttsx3
import speech_recognition as sr

from config import (
    SPEECH_RATE, VOICE_INDEX, LISTEN_TIMEOUT, PHRASE_TIME_LIMIT, MAX_RETRIES
)


def speechtx(text: str) -> None:
    """Speak text out loud and print/log it."""
    print(f"Assistant: {text}")
    logging.info(f"Spoke: {text}")

    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    if voices:
        idx = VOICE_INDEX if VOICE_INDEX < len(voices) else 0
        engine.setProperty('voice', voices[idx].id)
    engine.setProperty('rate', SPEECH_RATE)
    engine.say(text)
    engine.runAndWait()


def sptext() -> str:
    """Listen from mic and return recognized text (lowercase), or 'error' if it fails."""
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(
                source, timeout=LISTEN_TIMEOUT, phrase_time_limit=PHRASE_TIME_LIMIT
            )
        except sr.WaitTimeoutError:
            logging.warning("Listening timed out - no speech detected")
            return "error"

    for attempt in range(MAX_RETRIES):
        try:
            print("Recognizing...")
            data = recognizer.recognize_google(audio)
            print("You said:", data)
            logging.info(f"Heard: {data}")
            return data.lower()
        except sr.UnknownValueError:
            logging.warning(f"Attempt {attempt + 1}: couldn't understand audio")
            continue
        except sr.RequestError as e:
            logging.error(f"Speech recognition service error: {e}")
            speechtx("I can't reach the speech recognition service right now")
            return "error"

    print("Didn't catch that")
    return "error"
