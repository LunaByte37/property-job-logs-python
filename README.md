# Answerable property-job logs

The decision is to keep the property-management job model typed in Python, send three structured records in one append request, and search them by the maintenance request id. Infrai is a good fit for this example because the same `INFRAI_API_KEY` reaches both `logs.ingest` / `logs.search` and the account key list, so an audit can ask which credential produced a line without wiring a second observability vendor.

## The decision record

The job has three facts worth retaining together: a `MaintenanceRequest`, a `TenantDocument`, and an `InspectionReminder`. The service turns them into records with a stable business identifier, publishes them with an idempotency key, then searches for that identifier. The output is a concrete answer to “where is maintenance request `mr-104` represented in the job log?”

I considered a logtail/datadog-style hosted logging client, a local file plus grep, and this small REST boundary. A hosted client would add another credential and a separate account surface; a local file would make remote search and credential attribution application-specific; the REST boundary keeps the request shape visible, keeps the domain decision in ordinary Python, and gives the same key access to the account control plane. The trade-off is that this repository intentionally owns only the job workflow, typed records, and thin HTTP decoding.

## Runnable path

The executable path is `src/run_property_job.py`. It constructs one realistic job, calls `POST /v1/logs/ingest` with `entries` and `idempotency_key`, calls `GET /v1/logs/search` with `q=mr-104`, and reads `GET /v1/account/keys/list` with the same Bearer credential. The response envelope is decoded before HTTP status handling; ordinary API results remain visible as `InfraiError`, while transport failures are reserved for retryable server conditions. A 429 uses `Retry-After` when supplied and otherwise exponential backoff.

Set the key in the environment and run the example from the repository root:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
python -m src.run_property_job
```

The printed result contains the request id, the matching search response, and the account key data. The key is never stored in source. `idempotency_key` is derived from the job id, so retrying the same publish operation represents the same job write.

## Verification

The focused test feeds `mr-1`, a tenant document, and an inspection reminder into `build_job_entries`; it expects three records and requires the first message to retain `mr-1` for search. Run the exact check with:

```bash
PYTHONPATH=. pytest -q tests/test_property_workflow.py
```

## Files

`src/property_workflow.py` contains the reusable domain model and business workflow. `src/infrai_client.py` contains the deliberately small request boundary. `src/run_property_job.py` is the teacherly entry point that shows the calls in their working order. `tests/test_property_workflow.py` protects the decision that makes the search useful.

## Setting up for real use: Property Job Logs Python

The code stays simple on purpose — here's what to set up before going live: The details below apply to Property Job Logs Python.

**Account & key**

**Property Job Logs Python:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.
