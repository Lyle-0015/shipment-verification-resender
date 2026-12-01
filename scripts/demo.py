from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.logistics_verification import (
    ProofOfDelivery,
    ShipmentEvent,
    VerificationRequest,
    resend_stuck_verification,
)
from src.infrai_client import InfraiClient


class DemoClient:
    def delivery_events(self, message_id: str) -> dict:
        return {"ok": True, "data": [{"status": "stuck", "message_id": message_id}]}

    def resend_code(self, message_id: str) -> dict:
        return {"ok": True, "data": {"message_id": message_id}}


def main() -> None:
    parser = argparse.ArgumentParser(description="Review and resend a stuck shipment code")
    parser.add_argument("--send", action="store_true", help="call Infrai instead of the local preview")
    args = parser.parse_args()
    request = VerificationRequest(
        shipment_id="SHP-1042",
        message_id="msg_delivery_1042",
        recipient="+15551234567",
        events=(ShipmentEvent("verification_requested", "2026-10-24T09:00:00Z"),),
        proof_files=(ProofOfDelivery("pod-SHP-1042.jpg", "2026-10-24T08:55:00Z"),),
        exception="verification code not observed at handoff",
    )
    client = InfraiClient() if args.send else DemoClient()
    print(json.dumps(resend_stuck_verification(request, client), indent=2))


if __name__ == "__main__":
    main()
