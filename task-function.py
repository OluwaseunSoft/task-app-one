from datetime import datetime
from typing import Iterable, NamedTuple


class ScanEvent(NamedTuple):
    event_id: str
    shipment_id: str
    status: str
    scan_time: str


STATUS_RANK = {"picked_up": 0, "in_transit": 1, "delivered": 2}


def latest_statuses(events: Iterable[ScanEvent]) -> dict[str, str]:
    """Return the latest status per shipment from YYYY-MM-DD HH:MM scans in UTC."""
    seen: dict[str, tuple[str, str, datetime]] = {}
    latest: dict[str, tuple[datetime, int, str]] = {}

    for event_id, shipment_id, status, scan_time in events:
        timestamp = datetime.strptime(scan_time, "%Y-%m-%d %H:%M")
        payload = (shipment_id, status, timestamp)
        if event_id in seen:
            if seen[event_id] != payload:
                raise ValueError(f"Conflicting scan details for event ID {event_id!r}")
            continue
        seen[event_id] = payload

        if status not in STATUS_RANK:
            raise ValueError(f"Unknown shipment status {status!r}")
        candidate = (timestamp, STATUS_RANK[status], status)
        if shipment_id not in latest or candidate > latest[shipment_id]:
            latest[shipment_id] = candidate

    return {shipment_id: status for shipment_id, (_, _, status) in latest.items()}


if __name__ == "__main__":
    events = [
        ScanEvent("e1", "S1", "picked_up", "2026-01-01 9:00"),
        ScanEvent("e2", "S1", "in_transit", "2026-01-01 11:00"),
        ScanEvent("e2", "S1", "in_transit", "2026-01-01 11:00"),
        ScanEvent("e3", "S2", "picked_up", "2026-01-01 10:00"),
        ScanEvent("e4", "S1", "delivered", "2026-01-01 15:00"),
    ]
    expected = {"S1": "delivered", "S2": "picked_up"}
    assert latest_statuses(events) == expected
    assert latest_statuses(reversed(events)) == expected
    assert latest_statuses(events[:2]) == {"S1": "in_transit"}

    before_midnight = ScanEvent("e5", "S3", "in_transit", "2026-01-01 23:30")
    after_midnight = ScanEvent("e6", "S3", "delivered", "2026-01-02 00:15")
    assert latest_statuses([after_midnight, before_midnight]) == {"S3": "delivered"}

    tied = ScanEvent("e7", "S3", "delivered", before_midnight.scan_time)
    assert latest_statuses([before_midnight, tied]) == {"S3": "delivered"}
    assert latest_statuses([tied, before_midnight]) == {"S3": "delivered"}

    conflicting = before_midnight._replace(status="delivered")
    try:
        latest_statuses([before_midnight, conflicting])
    except ValueError as error:
        assert "e5" in str(error)
    else:
        raise AssertionError("Expected conflicting event IDs to be rejected")

    print(latest_statuses(events))
