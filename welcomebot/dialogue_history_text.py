"""Render answered turns as plain text for the model prompt."""

from welcomebot.dialogue_turn import DialogueTurn


def history_block(turns: list[DialogueTurn], empty_text: str) -> str:
    """One line per answered question, or the configured start marker."""
    if not turns:
        return empty_text
    lines = [
        f"- Question : {turn.prompt} | Choix : {turn.choice_label}"
        for turn in turns
    ]
    return "\n".join(lines)
