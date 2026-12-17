"""Render stands for the prompts and index them for the floorplan."""

from welcomebot.stand_record import StandRecord


def stands_for_prompt(stands: list[StandRecord]) -> str:
    """Stand lines the model cites by index on the finish step."""
    lines = [
        f"- index {stand.index} | {stand.title} | {stand.short_pitch} | tags: {', '.join(stand.tags)}"
        for stand in stands
    ]
    return "\n".join(lines)


def stands_by_index(stands: list[StandRecord]) -> dict[int, StandRecord]:
    """Map stand index to the record that carries its map pin."""
    return {stand.index: stand for stand in stands}
