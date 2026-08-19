"""
api/index.py
------------
This is the doorway Vercel uses. Vercel runs Python files inside the ``api/``
folder as serverless functions. We simply hand every request to our FastAPI app
(``webapp/main.py``), so the SAME code runs locally (via uvicorn) and on Vercel.

You normally never edit this file — the real app lives in webapp/main.py.
"""

import os
import sys

# Make sure the project root is importable so "from webapp.main import app" works
# no matter which folder Vercel starts us in.
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from webapp.main import app  # noqa: E402  (Vercel detects this ASGI `app`.)

__all__ = ["app"]
