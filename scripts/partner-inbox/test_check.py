import datetime as dt
import unittest

from check import format_message, messages_url, new_from_partner, parse_messages, trim_reservations

UTC = dt.timezone.utc
CHAT = "!abc123:beeper.local"


def msg(sort, **kw):
    return {"chatID": CHAT, "sortKey": str(sort), "timestamp": "2026-12-27T15:11:45.000Z", "type": "TEXT", **kw}


class PartnerInboxTest(unittest.TestCase):
    def test_the_only_url_is_the_pinned_chats_messages(self):
        self.assertEqual(messages_url(CHAT), "http://localhost:23373/v1/chats/%21abc123%3Abeeper.local/messages")
        self.assertTrue(messages_url(CHAT, "807931").endswith("/messages?cursor=807931&direction=before"))
        for bad in ("", "x/../search", "x?query=all"):
            with self.assertRaises(ValueError):
                messages_url(bad)

    def test_a_message_from_another_chat_stops_the_run(self):
        with self.assertRaises(SystemExit):
            parse_messages([msg(1, chatID="!other:beeper.local", text="hola")], CHAT)

    def test_reactions_hidden_and_deleted_are_dropped(self):
        items = [msg(1, text="hola"), msg(2, type="REACTION", isHidden=True), msg(3, text="x", isDeleted=True)]
        self.assertEqual([m["sort"] for m in parse_messages(items, CHAT)], [1])

    def test_photo_caption_is_kept(self):
        # The report that mattered in Dec 2026 was a caption on a photo, not a text.
        m = parse_messages([msg(5, type="IMAGE", text="regresa el 3 de enero\nme marca el 10")], CHAT)[0]
        line = format_message(m["sent"], m["from_me"], m["kind"], m["text"], True)
        self.assertEqual(line, "NEW 2026-12-27 09:11 Karen: [photo] regresa el 3 de enero / me marca el 10")

    def test_rich_text_becomes_plain(self):
        line = format_message(dt.datetime(2026, 12, 27, 15, 10, tzinfo=UTC), False, "TEXT", "7 dias <br>120$ &amp; <b>Yamaha</b>", False)
        self.assertEqual(line, "    2026-12-27 09:10 Karen: 7 dias / 120$ & Yamaha")

    def test_voice_note_is_flagged(self):
        line = format_message(dt.datetime(2026, 11, 7, 3, 29, tzinfo=UTC), False, "VOICE", None, False)
        self.assertEqual(line, "    2026-11-06 21:29 Karen: [voice note (not transcribed)]")

    def test_only_unseen_partner_messages_count(self):
        msgs = [{"sort": 5, "from_me": False}, {"sort": 9, "from_me": True}, {"sort": 12, "from_me": False}]
        self.assertEqual([m["sort"] for m in new_from_partner(msgs, 5)], [12])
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
