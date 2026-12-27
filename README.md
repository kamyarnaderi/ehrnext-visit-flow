# EHRNext Visit Flow

[راهنمای فارسی](docs/fa.md) · [Test runs](https://github.com/kamyarnaderi/ehrnext-visit-flow/actions) · [Contributing](CONTRIBUTING.md)

Two visits are booked back to back in one imaging room. Someone tries to move the second booking into the first. What happens to the original slot, the arrival queue and the history?

This independent educational project models a single day of appointment operations. It uses Python and an in-memory SQLite ledger. All examples use synthetic tickets. There are no patient records, clinical notes, files, external services or Frappe dependencies. This is a scheduling exercise, not a medical record system or a clinical priority algorithm.

## Run the experiment

From the repository root with Python 3.10+ and SQLite support, run these commands. No installation or network connection is required. CI also checks the installed package on Python 3.10 and 3.13.

```sh
python -m ehrnext_flow
python -m unittest discover -s tests -v
```

The [demo](ehrnext_flow/__main__.py) rejects a move into a busy room. The original reservations survive and the waiting list is sorted by scheduled start, even when the second ticket arrives first.

```text
Move declined: Room already reserved.
Waiting: DEMO-0001, DEMO-0002
1  DEMO-0001  CT-1  09:00  booked
2  DEMO-0002  CT-1  09:30  booked
3  DEMO-0002  CT-1  09:30  waiting
4  DEMO-0001  CT-1  09:00  waiting
5  DEMO-0001  CT-1  09:00  in_service
6  DEMO-0001  CT-1  09:00  complete
```

## Model a change

Install with `python -m pip install .` to import from another directory.

```python
from ehrnext_flow import Day

with Day() as day:
    slot = day.book("DEMO-0001", "CT-1", 540, 30)
    moved = day.move(slot.ticket, slot.revision, "CT-2", 555, 30)
    arrived = day.advance(moved.ticket, moved.revision, "arrive")
    assert day.waiting() == (arrived,)
    assert day.history()[0].visit == slot
```

| Current state | Operation | Result |
| --- | --- | --- |
| New ticket | book | booked |
| booked | move | booked at the new slot |
| booked | arrive | waiting |
| waiting | start | in_service if room is free |
| in_service | finish | complete |
| booked or waiting | cancel | cancelled, slot released |

Times are whole minutes after midnight in one local day. Intervals include their start and exclude their end. A completed visit retains its historical slot. Cancelled and completed tickets cannot be reused. Rooms are CT-1, CT-2 and MR-1. Tickets use the form DEMO-0001.

Each accepted change appends a numbered event. The current view selects the latest revision per ticket. Reusing an old revision raises `VisitError`. The queue uses ticket order to break ties. One connection serves a single simulation, with no background clock, persistent audit storage, multi-user locking or authentication. Closing the day discards its contents.

## Find the free slots

Run `python -m examples.free_intervals` from the repository root. The
[worked example](examples/free_intervals.py) uses only `Day.history()`:
it moves the second of two adjacent CT-1 bookings and cancels the first.
The free intervals between 09:00 and 11:00 are:

```text
09:00–10:00
10:30–11:00
```

A move leaves the old booking in the history, so select the latest revision
of each ticket *before* filtering by room or cancellation status.

## Roadmap

- [x] Add an exercise measuring free intervals around a cancelled booking.
- [ ] Compare two room allocation strategies on the same generated day.

Use only generated inputs in [feedback](https://github.com/kamyarnaderi/ehrnext-visit-flow/issues/new?template=feedback.md).

[MIT license](LICENSE)
