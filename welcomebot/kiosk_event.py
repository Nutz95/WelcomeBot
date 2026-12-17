"""One readable host line for the visit. HTTP polls stay silent."""


def kiosk_event(message: str) -> None:
    """Print one operational line. Do not use this for access logs."""
    print(f"[kiosk] {message}", flush=True)
