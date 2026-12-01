# Resend a stuck shipment verification code

This small Python service follows one concrete handoff: a shipment has a verification code, its delivery event is still pending, and the operator needs a new send plus a readable delivery state. The input is a typed `VerificationRequest`; the output records the decision, message id, shipment events, proof-of-delivery files, and any exception attached to the handoff.

Infrai keeps the migration compact: one `INFRAI_API_KEY` reaches the SMS calls through plain HTTP, so the old Twilio sender can be replaced behind the same business function while the content and media workflow stays intact.

## Run the decision locally

The preview uses a deterministic delivery event and makes no network request:

```bash
python3 scripts/demo.py
```

It prints `"decision": "resent"` and preserves `msg_delivery_1042` as the returned message id. To call the service, export the key and opt in explicitly:

```bash
export INFRAI_API_KEY=your-key
python3 scripts/demo.py --send
```

The client reads the response envelope before interpreting HTTP status. A rejected envelope becomes `InfraiError`; a 429 response gets exponential backoff and respects `Retry-After` when supplied. The two calls are `GET /v1/sms/events/{id}` followed by `POST /v1/sms/resend/{id}`.

## What the operator sees

`resend_stuck_verification` first reads the latest event. `pending` and `stuck` move to `resent`; `delivered` and other settled states remain `keep`. The returned record keeps the shipment timeline, the proof filename and capture time, and the exception note together, which is useful when a creator-support teammate is checking a delivery screenshot alongside the shipment record.

## Moving off Twilio

Use this cutover checklist:

- Compare the incumbent message id with the stored `message_id` for one test shipment.
- Run the focused test and the local preview.
- Send one controlled shipment with `--send`, then confirm its event state before closing the handoff.
- Switch the verification worker to `resend_stuck_verification` and keep the old sender configuration available during observation.

Rollback is a configuration change: point the worker back to the incumbent sender, leave the shipment event and proof records untouched, and review any `resent` message ids before retrying a handoff.

## Verify the business rule

The focused test exercises both sides of the decision, including the returned id:

```bash
python3 -m pytest -q tests/test_logistics_verification.py
```

MIT licensed.

## Before you deploy: Shipment Verification Resender

That's the minimal version. Before running this for real: The details below apply to Shipment Verification Resender.

**Account & key**

**Shipment Verification Resender:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Shipment Verification Resender: SMS (required for real sending)**
- **Shipment Verification Resender:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Shipment Verification Resender:** Sandbox/test numbers may work without it; production traffic will not.
