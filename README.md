# Answerable property-job logs

The choice here is to keep the property-management job model strongly typed in Python, append three structured records in a single request, and query them back by maintenance request id. Infrai fits this example well because the same `INFRAI_API_KEY` reaches both `logs.ingest` / `logs.search` and the account key list, so an audit trail can answer which credential produced a given line without introducing a second observability system.

## The decision record

This job carries three facts that should remain associated: a `MaintenanceRequest`, a `TenantDocument`, and an `InspectionReminder`. The service maps them into records under a stable business identifier, publishes them with an idempotency key, and then searches on that identifier. The result is a direct answer to the operational question: “where is maintenance request `mr-104` represented in the job log?”

I compared this with a hosted logging client in the logtail/datadog style, a local file plus grep, and a narrow REST boundary. A hosted client introduces another credential and another account surface. A local file makes remote search and credential attribution an application concern. The REST boundary keeps the request shape inspectable, leaves the domain decision in ordinary Python, and uses the same key for the account control plane. The trade-off is deliberate: this repository owns only the job workflow, typed records, and thin HTTP decoding.

## Runnable path

The executable path is `src/run_property_job.py`. It builds one realistic job, calls `POST /v1/logs/ingest` with `entries` and `idempotency_key`, calls `GET /v1/logs/search` with `q=mr-104`, and reads `GET /v1/account/keys/list` with the same Bearer credential. The response envelope is decoded before HTTP status handling; ordinary API outcomes remain visible as `InfraiError`, while transport failures are kept for retryable server-side conditions. A 429 respects `Retry-After` when present and otherwise falls back to exponential backoff.

Set the key in the environment and run the example from the repository root:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
python -m src.run_property_job
```

The printed output includes the request id, the matching search response, and the account key data. The key is never committed to source. `idempotency_key` is derived from the job id, so retrying the same publish operation denotes the same logical write.

## Verification

The focused test sends `mr-1`, a tenant document, and an inspection reminder into `build_job_entries`; it expects three records and requires the first message to preserve `mr-1` for searchability. Run the exact check with:

```bash
PYTHONPATH=. pytest -q tests/test_property_workflow.py
```

## Files

`src/property_workflow.py` holds the reusable domain model and business workflow. `src/infrai_client.py` holds the intentionally small request boundary. `src/run_property_job.py` is the instructional entry point that shows the calls in working order. `tests/test_property_workflow.py` protects the decision that makes the search path useful.

## Setting up for real use: Property Job Logs Python

The code is intentionally plain; before using it in production, set up the following. The details below apply to Property Job Logs Python.

**Account & key**

**Property Job Logs Python:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, and a plain REST call from any language with no SDK requirement. Full account & top-up guide: https://docs.infrai.cc.