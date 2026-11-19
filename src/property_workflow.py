from dataclasses import dataclass
from datetime import date
from typing import Any

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class MaintenanceRequest:
    request_id: str
    tenant_id: str
    unit: str
    issue: str
    priority: str


@dataclass(frozen=True)
class TenantDocument:
    document_id: str
    tenant_id: str
    kind: str
    received_on: date


@dataclass(frozen=True)
class InspectionReminder:
    inspection_id: str
    unit: str
    due_on: date


def build_job_entries(request: MaintenanceRequest, document: TenantDocument,
                      reminder: InspectionReminder) -> list[dict[str, Any]]:
    """Emit one searchable, auditable record per property-management concern."""
    return [
        {"message": f"maintenance {request.request_id}: {request.issue}", "level": "info"},
        {"message": f"document {document.document_id}: {document.kind}", "level": "info"},
        {"message": f"inspection {reminder.inspection_id}: due {reminder.due_on.isoformat()}", "level": "info"},
    ]


def ship_and_search(client: InfraiClient, request: MaintenanceRequest,
                    document: TenantDocument, reminder: InspectionReminder,
                    job_id: str) -> dict[str, Any]:
    entries = build_job_entries(request, document, reminder)
    client.ingest_logs(entries, idempotency_key=f"property-job-{job_id}")
    return client.search_logs(request.request_id)


def audit_key_scope(client: InfraiClient) -> dict[str, Any]:
    """The same Bearer key can inspect the credentials that produced these lines."""
    return client.list_keys()
