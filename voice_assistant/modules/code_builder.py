"""
Generates code with the local coder model and writes it to disk as a project.

Honest limitation: this writes a single-file script per request. It does not
autonomously architect and self-test multi-file applications the way a hosted
frontier coding agent would -- that's a materially harder problem. Treat this
as "fast first draft generator," and plan to review/run/fix the output yourself.
"""

import os
import re
import logging
from datetime import datetime

from config import PROJECTS_DIR


def _strip_code_fences(code: str) -> str:
    """Remove ```python / ``` fences if the model added them anyway."""
    code = re.sub(r"^```[a-zA-Z]*\n", "", code.strip())
    code = re.sub(r"\n```$", "", code.strip())
    return code.strip()


def build_project(request: str, ask_coder_fn, filename: str = None) -> str:
    """
    Ask the local coder model to write code for `request`, save it, return the path.
    `ask_coder_fn` is passed in from llm.py to avoid a circular import.
    """
    os.makedirs(PROJECTS_DIR, exist_ok=True)

    prompt = f"Write complete, working Python code for the following request:\n{request}"
    code = ask_coder_fn(prompt)
    code = _strip_code_fences(code)

    if not filename:
        filename = f"project_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
    if not filename.endswith(".py"):
        filename += ".py"

    path = os.path.join(PROJECTS_DIR, filename)

    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)
        logging.info(f"Wrote generated project: {path}")
        return path
    except Exception as e:
        logging.error(f"Failed to save generated project: {e}")
        return f"[Error saving project: {e}]"
