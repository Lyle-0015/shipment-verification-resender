"""Business workflow for a shipment verification-code resend."""

from dataclasses import dataclass, field
from typing import Any

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class ProofOfDelivery:
    file_name: str
    captured_at: str


@dataclass(frozen=True)
class ShipmentEvent:
    name: str
    occurred_at: str
    note: str = ""


@dataclass(frozen=True)
class VerificationRequest:
    shipment_id: str
    message_id: str
    recipient: str
    events: tuple[ShipmentEvent, ...] = field(default_factory=tuple)
    proof_files: tuple[ProofOfDelivery, ...] = field(default_factory=tuple)
    exception: str | None = None


def resend_stuck_verification(request: VerificationRequest, client: InfraiClient) -> dict[str, Any]:
    """Resend only when the latest delivery event says the code is still pending."""
    events = client.delivery_events(request.message_id).get("data", [])
    latest = events[-1] if events else {}
    state = latest.get("status", "unknown") if isinstance(latest, dict) else "unknown"
    if state not in {"pending", "stuck"}:
        return {"shipment_id": request.shipment_id, "decision": "keep", "delivery_state": state}

    resend = client.resend_code(request.message_id)
    return {
        "shipment_id": request.shipment_id,
        "decision": "resent",
        "delivery_state": state,
        "message_id": resend.get("data", {}).get("message_id", request.message_id),
        "events": [event.__dict__ for event in request.events],
        "proof_files": [proof.__dict__ for proof in request.proof_files],
        "exception": request.exception,
    }
