from datetime import date

from src.property_workflow import (
    InspectionReminder,
    MaintenanceRequest,
    TenantDocument,
    build_job_entries,
)


def test_job_entries_keep_the_request_id_searchable():
    request = MaintenanceRequest("mr-1", "tenant-1", "2A", "boiler inspection", "normal")
    document = TenantDocument("doc-1", "tenant-1", "identity", date(2026, 1, 2))
    reminder = InspectionReminder("insp-1", "2A", date(2026, 1, 9))

    entries = build_job_entries(request, document, reminder)

    assert entries[0]["message"].startswith("maintenance mr-1:")
    assert len(entries) == 3
