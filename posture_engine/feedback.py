"""
feedback.py
-----------
Turns dry "issue codes" (like ``forward_head``) into friendly coaching messages
that we can show on screen. Keeping the words here means a non-coder teammate can
reword the advice without breaking any logic.
"""

from . import config

# Each issue maps to (short on-screen tag, longer spoken-style advice).
MESSAGES = {
    config.ISSUE_FORWARD_HEAD: (
        "Chin back",
        "Your head is leaning forward. Pull your chin back and stack your ears over your shoulders.",
    ),
    config.ISSUE_SLOUCH: (
        "Sit tall",
        "Your back is slouching. Straighten up and imagine a string pulling the top of your head to the ceiling.",
    ),
    config.ISSUE_UNEVEN_SHOULDERS: (
        "Level shoulders",
        "One shoulder is higher than the other. Relax and bring both shoulders to the same height.",
    ),
}

GOOD_MESSAGE = ("Great posture!", "Nice and upright. Keep it up!")
NO_PERSON_MESSAGE = ("No person detected", "Step into the camera's view so we can see your upper body.")


def messages_for(issues):
    """Return a list of (tag, advice) pairs for the given issue codes."""
    return [MESSAGES[i] for i in issues if i in MESSAGES]
