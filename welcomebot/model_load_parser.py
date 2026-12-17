"""Read LM Studio's model list once for health and for the startup load."""

import json

from welcomebot.loaded_instance import LoadedInstance
from welcomebot.model_load_plan import ModelLoadPlan
from welcomebot.model_load_state import ModelLoadState


def parse_loaded_instances(payload: str) -> list[LoadedInstance]:
    """Read a v1 or v0 model list. A payload that is not a list is an error."""
    try:
        loaded = json.loads(payload)
    except json.JSONDecodeError as error:
        raise ValueError("model list is not JSON") from error
    if not isinstance(loaded, dict):
        raise ValueError("model list is not a mapping")
    models = loaded.get("models")
    if isinstance(models, list):
        return _v1_instances(models)
    data = loaded.get("data")
    if isinstance(data, list):
        return _v0_instances(data)
    raise ValueError("model list has no models")


def parse_model_load(payload: str, model_id: str) -> ModelLoadState:
    """Find model_id in the shared instance list."""
    return _state_for(parse_loaded_instances(payload), model_id)


def parse_model_load_plan(payload: str, model_id: str, minimum_context: int) -> ModelLoadPlan:
    """Keep a loaded model when its id matches and its context is large enough."""
    return _plan_for(parse_loaded_instances(payload), model_id, minimum_context)


def _plan_for(instances: list[LoadedInstance], model_id: str, minimum_context: int) -> ModelLoadPlan:
    ready = any(_is_ready(instance, model_id, minimum_context) for instance in instances)
    if ready:
        return ModelLoadPlan(already_ready=True, unload_ids=[])
    unload_ids = [
        instance.instance_id
        for instance in instances
        if instance.loaded and instance.instance_id != ""
    ]
    return ModelLoadPlan(already_ready=False, unload_ids=unload_ids)


def _state_for(instances: list[LoadedInstance], model_id: str) -> ModelLoadState:
    for instance in instances:
        if instance.model_key == model_id:
            return ModelLoadState(
                found=True,
                loaded=instance.loaded,
                context_tokens=instance.context_tokens,
            )
    return ModelLoadState(found=False, loaded=False, context_tokens=0)


def _is_ready(instance: LoadedInstance, model_id: str, minimum_context: int) -> bool:
    return (
        instance.loaded
        and instance.model_key == model_id
        and instance.context_tokens >= minimum_context
    )


def _v1_instances(models: list[dict[str, str]]) -> list[LoadedInstance]:
    found: list[LoadedInstance] = []
    for item in models:
        if not isinstance(item, dict):
            continue
        key = _text(item, "key") or _text(item, "id")
        rows = item.get("loaded_instances")
        if key == "" or not isinstance(rows, list):
            continue
        for row in rows:
            instance = _v1_row(row, key)
            if instance is not None:
                found.append(instance)
    return found


def _v1_row(row: dict[str, str], key: str) -> LoadedInstance | None:
    if not isinstance(row, dict):
        return None
    instance_id = _text(row, "id")
    if instance_id == "":
        return None
    return LoadedInstance(
        instance_id=instance_id,
        model_key=key,
        context_tokens=_context(row),
        loaded=True,
    )


def _v0_instances(data: list[dict[str, str]]) -> list[LoadedInstance]:
    found: list[LoadedInstance] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        model_key = _text(item, "id")
        if model_key == "":
            continue
        context = _int(item, "loaded_context_length")
        found.append(
            LoadedInstance(
                instance_id="",
                model_key=model_key,
                context_tokens=context if context >= 0 else 0,
                loaded=item.get("state") == "loaded",
            )
        )
    return found


def _context(row: dict[str, str]) -> int:
    config = row.get("config")
    if isinstance(config, dict):
        parsed = _int(config, "context_length")
        if parsed >= 0:
            return parsed
    parsed = _int(row, "context_length")
    return parsed if parsed >= 0 else 0


def _text(item: dict[str, str], key: str) -> str:
    value = item.get(key)
    if isinstance(value, str):
        return value
    return ""


def _int(item: dict[str, str], key: str) -> int:
    value = item.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        return -1
    return value
