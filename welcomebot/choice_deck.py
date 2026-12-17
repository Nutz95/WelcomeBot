"""Build the gauge chips and always keep reset on the last, bottom zone."""

from welcomebot.choice_kind import ChoiceKind
from welcomebot.flow_settings import FlowSettings
from welcomebot.offered_choice import OfferedChoice
from welcomebot.parsed_choice import ParsedChoice
from welcomebot.persona_pair import PersonaPair


def guide_deck(personas: list[PersonaPair], flow: FlowSettings) -> list[OfferedChoice]:
    """Offer a few guides, then the reset chip on the bottom zone."""
    offered = personas[: flow.guides_offered]
    content = [
        OfferedChoice(
            id=persona.id,
            label=persona.alias,
            zone=index + 1,
            kind=ChoiceKind.guide,
            avatar=persona.avatar_asset,
        )
        for index, persona in enumerate(offered)
    ]
    return _with_reset(content, flow)


def answer_deck(choices: list[ParsedChoice], flow: FlowSettings) -> list[OfferedChoice]:
    """Offer model answers, then the reset chip on the bottom zone."""
    room = flow.choice_slots - 1
    content = [
        OfferedChoice(
            id=choice.id,
            label=choice.label,
            zone=index + 1,
            kind=ChoiceKind.answer,
        )
        for index, choice in enumerate(choices[:room])
    ]
    return _with_reset(content, flow)


def finish_deck(flow: FlowSettings) -> list[OfferedChoice]:
    """One reset chip on the last zone. The gauge still draws every slot."""
    return [
        OfferedChoice(
            id=flow.reset_choice_id,
            label=flow.reset_choice_label,
            zone=flow.choice_slots,
            kind=ChoiceKind.reset,
        )
    ]


def retry_deck(flow: FlowSettings) -> list[OfferedChoice]:
    """Offer retry, then the reset chip on the bottom zone."""
    content = [
        OfferedChoice(
            id=flow.retry_choice_id,
            label=flow.retry_choice_label,
            zone=1,
            kind=ChoiceKind.retry,
        )
    ]
    return _with_reset(content, flow)


def _with_reset(content: list[OfferedChoice], flow: FlowSettings) -> list[OfferedChoice]:
    reset = OfferedChoice(
        id=flow.reset_choice_id,
        label=flow.reset_choice_label,
        zone=len(content) + 1,
        kind=ChoiceKind.reset,
    )
    return [*content, reset]
