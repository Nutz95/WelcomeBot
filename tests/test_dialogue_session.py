"""Visitor steps, the reserved reset chip, reading time, and idle timeout."""

import random

from welcomebot.choice_kind import ChoiceKind
from welcomebot.dialogue_session import DialogueSession
from welcomebot.flow_loader import load_flow
from welcomebot.guide_draw import GuideDraw
from welcomebot.parsed_choice import ParsedChoice
from welcomebot.parsed_step import ParsedStep
from welcomebot.persona_pair import PersonaPair
from welcomebot.repo_paths import config_path
from welcomebot.session_phase import SessionPhase
from welcomebot.step_kind import StepKind


def _session() -> DialogueSession:
    flow = load_flow(config_path("flow.yaml"))
    personas = [
        PersonaPair(id="a", alias="Guide A", avatar_label="A", avatar_asset="a.svg", voice="voix a"),
        PersonaPair(id="b", alias="Guide B", avatar_label="B", avatar_asset="b.svg", voice="voix b"),
        PersonaPair(id="c", alias="Guide C", avatar_label="C", avatar_asset="c.svg", voice="voix c"),
    ]
    guides = GuideDraw(personas, random.Random(1))
    session = DialogueSession(flow, guides, {0, 2})
    session.start(0.0)
    return session


def test_reset_chip_is_the_bottom_zone() -> None:
    session = _session()
    state = session.view_state(0.0)
    flow = load_flow(config_path("flow.yaml"))
    assert state.phase == SessionPhase.guide
    assert state.choices[-1].label == flow.reset_choice_label
    assert state.choices[-1].kind == ChoiceKind.reset
    assert state.choices[-1].zone == len(state.choices)


def test_thinking_accepts_only_reset() -> None:
    session = _session()
    assert session.choose(1, 1.0).run_model
    session.begin_wait()
    ignored = session.choose(1, 2.0)
    assert not ignored.accepted
    assert session.view_state(2.0).phase == SessionPhase.thinking
    reset_zone = next(
        choice.zone for choice in session.view_state(2.0).choices if choice.kind == ChoiceKind.reset
    )
    reset = session.choose(reset_zone, 3.0)
    assert reset.accepted
    assert not reset.run_model
    assert session.view_state(3.0).phase == SessionPhase.guide
    assert session.view_state(3.0).history == []


def test_finish_reading_time_arms_reset_then_idle_restarts() -> None:
    session = _session()
    flow = load_flow(config_path("flow.yaml"))
    session.choose(1, 1.0)
    session.apply_step(
        ParsedStep(
            kind=StepKind.finish,
            prompt="Va voir la cuisine.",
            choices=[],
            stand_indexes=[0, 99],
        ),
        2.0,
    )
    state = session.view_state(2.0)
    assert state.phase == SessionPhase.finish
    assert state.advice == "Va voir la cuisine."
    assert state.stand_indexes == [0]
    assert [choice.label for choice in state.choices] == [flow.reset_choice_label]
    assert state.choices[0].zone == flow.choice_slots
    assert state.choices[0].kind == ChoiceKind.reset
    assert not state.reset_ready
    assert not state.input_enabled
    assert state.timeout_kind == "reading"
    early = session.choose(flow.choice_slots, 2.0 + flow.finish_read_sec - 0.1)
    assert not early.accepted
    ready_at = 2.0 + flow.finish_read_sec
    ready = session.view_state(ready_at)
    assert ready.reset_ready
    assert ready.timeout_kind == "idle"
    session.tick(2.0 + flow.session_idle_sec - 0.1)
    assert session.view_state(ready_at).phase == SessionPhase.finish
    session.tick(2.0 + flow.session_idle_sec + 0.1)
    assert session.view_state(ready_at).phase == SessionPhase.guide


def test_finish_reset_restarts_after_reading() -> None:
    session = _session()
    flow = load_flow(config_path("flow.yaml"))
    session.choose(1, 1.0)
    session.apply_step(
        ParsedStep(kind=StepKind.finish, prompt="Conseil.", choices=[], stand_indexes=[0]),
        2.0,
    )
    outcome = session.choose(flow.choice_slots, 2.0 + flow.finish_read_sec + 0.1)
    assert outcome.accepted
    assert session.view_state(20.0).phase == SessionPhase.guide


def test_answer_is_kept_in_history() -> None:
    session = _session()
    session.choose(1, 1.0)
    session.apply_step(
        ParsedStep(
            kind=StepKind.ask,
            prompt="Tu aimes quoi ?",
            choices=[
                ParsedChoice(id="feu", label="Le feu"),
                ParsedChoice(id="code", label="Le code"),
                ParsedChoice(id="route", label="La route"),
            ],
            stand_indexes=[],
        ),
        2.0,
    )
    assert session.choose(1, 3.0).run_model
    history = session.view_state(3.0).history
    assert history[0].prompt == "Tu aimes quoi ?"
    assert history[0].choice_label == "Le feu"
    assert session.view_state(3.0).choices[-1].label == "On recommence"


def test_arm_in_a_zone_postpones_the_idle_restart() -> None:
    session = _session()
    flow = load_flow(config_path("flow.yaml"))
    session.note_activity(flow.session_idle_sec - 1)
    session.tick(flow.session_idle_sec + 1)
    assert session.view_state(flow.session_idle_sec + 1).phase == SessionPhase.guide
    assert session.generation() == 1
    session.tick((flow.session_idle_sec - 1) + flow.session_idle_sec + 0.1)
    assert session.generation() == 2
