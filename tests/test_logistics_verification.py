from src.logistics_verification import VerificationRequest, resend_stuck_verification


class EventsClient:
    def __init__(self, status: str) -> None:
        self.status = status
        self.resends = 0

    def delivery_events(self, message_id: str) -> dict:
        return {"ok": True, "data": [{"status": self.status}]}

    def resend_code(self, message_id: str) -> dict:
        self.resends += 1
        return {"ok": True, "data": {"message_id": "new-message"}}


def test_stuck_code_is_resent_and_delivered_id_is_returned() -> None:
    client = EventsClient("stuck")
    result = resend_stuck_verification(
        VerificationRequest("SHP-1", "old-message", "+15550000000"), client
    )
    assert result["decision"] == "resent"
    assert result["message_id"] == "new-message"
    assert client.resends == 1


def test_delivered_code_is_kept() -> None:
    client = EventsClient("delivered")
    result = resend_stuck_verification(
        VerificationRequest("SHP-2", "message", "+15550000001"), client
    )
    assert result == {"shipment_id": "SHP-2", "decision": "keep", "delivery_state": "delivered"}
    assert client.resends == 0
