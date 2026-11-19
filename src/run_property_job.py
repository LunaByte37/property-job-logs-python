from datetime import date

from .infrai_client import InfraiClient
from .property_workflow import (
    InspectionReminder,
    MaintenanceRequest,
    TenantDocument,
    audit_key_scope,
    ship_and_search,
)


def main() -> None:
    request = MaintenanceRequest("mr-104", "tenant-7", "4B", "leaking kitchen tap", "high")
    document = TenantDocument("doc-22", "tenant-7", "lease", date(2026, 10, 20))
    reminder = InspectionReminder("insp-31", "4B", date(2026, 11, 2))
    client = InfraiClient()
    result = ship_and_search(client, request, document, reminder, job_id="mr-104")
    keys = audit_key_scope(client)
    print({"matched_request": request.request_id, "search_result": result, "key_control_plane": keys})


if __name__ == "__main__":
    main()
