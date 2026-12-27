"""Find gaps in a synthetic room schedule from Day.history(), without SQL."""

from ehrnext_flow import Day


def free_intervals(history, room, start, end):
    """Return free half-open intervals within [start, end), in minutes."""
    # History is in event order. Take the last revision *before* filtering:
    # otherwise a move to another room or a cancellation can leave a ghost slot.
    latest = {event.visit.ticket: event.visit for event in history}
    busy = sorted(
        (max(start, visit.start), min(end, visit.end))
        for visit in latest.values()
        if (
            visit.room == room
            and visit.state != "cancelled"
            and visit.start < end
            and start < visit.end
        )
    )

    free = []
    cursor = start
    for left, right in busy:
        if cursor < left:  # Equal endpoints are adjacent, not a gap.
            free.append((cursor, left))
        cursor = max(cursor, right)
    if cursor < end:
        free.append((cursor, end))
    return free


def clock(minute):
    return f"{minute // 60:02}:{minute % 60:02}"


if __name__ == "__main__":
    with Day() as day:
        first = day.book("DEMO-0001", "CT-1", 540, 30)
        second = day.book("DEMO-0002", "CT-1", 570, 30)
        day.move(second.ticket, second.revision, "CT-1", 600, 30)
        day.advance(first.ticket, first.revision, "cancel")
        for start, end in free_intervals(day.history(), "CT-1", 540, 660):
            print(f"{clock(start)}–{clock(end)}")
