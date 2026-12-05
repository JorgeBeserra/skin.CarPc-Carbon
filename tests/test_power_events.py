import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from lib.power_events import ACK_COMMAND, PowerEvents  # noqa: E402


class PowerEventsTest(unittest.TestCase):
    def setUp(self):
        self.sent, self.notes, self.downs = [], [], []
        self.pe = PowerEvents(send=lambda c: self.sent.append(c) or True,
                              notify=lambda t, m: self.notes.append((t, m)),
                              power_down=lambda: self.downs.append(1))

    def test_warning_and_cancel_only_notify(self):
        self.assertTrue(self.pe.handle("ShutdownForInactivity"))
        self.assertTrue(self.pe.handle("ShutdownCanceled"))
        self.assertEqual(len(self.notes), 2)
        self.assertEqual(self.sent, [])
        self.assertEqual(self.downs, [])

    def test_shutting_down_acks_and_powers_down_once(self):
        for _ in range(3):  # o ESP32 repete ate receber a resposta
            self.assertTrue(self.pe.handle("ShuttingDown"))
        self.assertEqual(self.sent, [ACK_COMMAND] * 3)
        self.assertEqual(self.downs, [1])

    def test_ack_is_sent_before_power_down(self):
        order = []
        pe = PowerEvents(send=lambda c: order.append("ack") or True, notify=lambda t, m: None,
                         power_down=lambda: order.append("down"))
        pe.handle("ShuttingDown")
        self.assertEqual(order, ["ack", "down"])

    def test_powers_down_even_if_ack_fails(self):
        pe = PowerEvents(send=lambda c: False, notify=lambda t, m: None,
                         power_down=lambda: self.downs.append(1))
        pe.handle("ShuttingDown")
        self.assertEqual(self.downs, [1])

    def test_no_notifications_after_shutdown_started(self):
        self.pe.handle("ShuttingDown")
        self.pe.handle("ShutdownForInactivity")
        self.assertEqual(self.notes, [])

    def test_other_lines_are_ignored(self):
        for line in ("ShutdownAck", "PowerOff", "1000 : 3b3 S 0 8 5 40 0 0 0 0 80 0", "ADC Click: 3650", ""):
            self.assertFalse(self.pe.handle(line))
        self.assertEqual((self.sent, self.notes, self.downs), ([], [], []))


if __name__ == "__main__":
    unittest.main()
