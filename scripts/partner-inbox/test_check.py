import datetime as dt
import unittest

from check import apple_to_dt, format_message, new_from_partner, trim_reservations

UTC = dt.timezone.utc


class PartnerInboxTest(unittest.TestCase):
    def test_apple_epoch(self):
        self.assertEqual(apple_to_dt(0), dt.datetime(2001, 1, 1, tzinfo=UTC))

    def test_photo_caption_is_kept(self):
        # The report that mattered in Dec 2026 was a caption on a photo, not a text.
        line = format_message(dt.datetime(2026, 12, 27, 15, 11, tzinfo=UTC), False, 1, None,
                              "regresa el 3 de enero\nme marca el 10", True)
        self.assertEqual(line, "NEW 2026-12-27 09:11 Karen: [photo] regresa el 3 de enero / me marca el 10")

    def test_voice_note_is_flagged(self):
        line = format_message(dt.datetime(2026, 11, 7, 3, 29, tzinfo=UTC), False, 3, None, None, False)
        self.assertIn("voice note (not transcribed)", line)
        self.assertTrue(line.startswith("    2026-11-06 21:29 Karen"))

    def test_only_unseen_partner_messages_count(self):
        msgs = [{"id": 5, "from_me": False}, {"id": 9, "from_me": True}, {"id": 12, "from_me": False}]
        self.assertEqual([m["id"] for m in new_from_partner(msgs, 5)], [12])
        self.assertEqual(new_from_partner(msgs, 12), [])

    def test_private_fields_never_reach_the_model(self):
        rows = [{"_id": "a", "code": "KJ-TEST-001", "bikeId": "b1", "startDate": "2026-12-01",
                 "endDate": "2026-12-03", "docNumber": "X123", "docOcrRawJson": "{}", "phoneNum": "555"},
                {"_id": "b", "code": "KJ-TEST-002", "bikeId": "b1", "startDate": "2026-01-01", "endDate": "2026-01-02"}]
        out = trim_reservations(rows, {"b1": "Yamaha White"}, "2026-09-01")
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["bike"], "Yamaha White")
        for private in ("docNumber", "docOcrRawJson", "phoneNum", "bikeId"):
            self.assertNotIn(private, out[0])


if __name__ == "__main__":
    unittest.main()
