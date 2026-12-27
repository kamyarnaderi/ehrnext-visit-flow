import unittest

from ehrnext_flow import Day
from examples.free_intervals import free_intervals


class FreeIntervalTests(unittest.TestCase):
    def test_adjacent_bookings_then_move_and_cancel(self):
        with Day() as day:
            first = day.book("DEMO-0001", "CT-1", 540, 30)
            second = day.book("DEMO-0002", "CT-1", 570, 30)
            self.assertEqual(
                free_intervals(day.history(), "CT-1", 540, 660), [(600, 660)]
            )

            day.move(second.ticket, second.revision, "CT-1", 600, 30)
            day.advance(first.ticket, first.revision, "cancel")
            self.assertEqual(
                free_intervals(day.history(), "CT-1", 540, 660),
                [(540, 600), (630, 660)],
            )

    def test_room_move_and_completed_booking_crossing_window_start(self):
        with Day() as day:
            moved = day.book("DEMO-0001", "CT-1", 570, 30)
            day.move(moved.ticket, moved.revision, "CT-2", 570, 30)
            visit = day.book("DEMO-0002", "CT-1", 530, 30)
            for action in ("arrive", "start", "finish"):
                visit = day.advance(visit.ticket, visit.revision, action)
            self.assertEqual(
                free_intervals(day.history(), "CT-1", 540, 600), [(560, 600)]
            )
