# Data change log

Every hand-made change to **production data** (Convex `tough-meadowlark-233`)
lands here: what changed, why, the evidence, and how it was applied. Customer
names are **never** written here (see `CLAUDE.md`). Rows are identified by
booking code; the name is in the admin app.

Each change is also tagged in the database itself: the booking's or payment's
`notes` field carries the tag in brackets (e.g. `[backfill 2026-11-07]`), so
the admin app shows where a figure came from.

---

## 2026-11-07: back-fill of Jun–Nov rentals and payments

**Why.** No payment had been recorded in the app since 2026-07-11. Karen took
bookings through the renter site but never used the admin, so they stayed
"pending", and some rentals were only reported in WhatsApp. Revenue and the
partner split were understated.

**Evidence.** Karen's WhatsApp messages (dates quoted below), JJ's
Venmo/Wise statements, and the bookings already in the app. Where no digital
payment was found, the rental is assumed **paid in cash to Karen** (agreed by
JJ on 2026-11-07).

**How.** A one-off script using the admin API (logged in as JJ), run first as
a dry run and then applied; it is idempotent (re-running plans 0 changes). A
full table export was taken first and kept locally, outside git. The script
itself contains customer names, so it is not committed.

**Effect.** All-time received revenue went from **$6,237** to **$6,917**
(**+$680**), across 70 bookings and 70 payments.

### Payments recorded on existing bookings

| Booking | Rental | Bike | Change | Evidence |
|---|---|---|---|---|
| KJ-GFT3-624 | Jul 26–31 | Yamaha | +$90 cash (Karen), → returned | Karen Jul 26: rented the Yamaha 5 days, paid in córdobas |
| KJ-BLE2-644 | Aug 4–8 | Genesis blue | price $72 → **$80** agreed; +$80 cash (Karen), → returned | Karen Aug 4: "4 días a $20 por día" |
| KJ-9AK7-410 | Aug 11–17 | Yamaha | +$108 cash (Karen), → returned | booking forwarded by Karen Aug 11; cash assumed |
| KJ-K5GZ-361 | Aug 22–29 | Yamaha | price $108 → **$120** agreed; +$120 cash (Karen), → returned | Karen Aug 22: "120$ una semana" |
| KJ-TRMC-925 | Oct 20–22 | Genesis blue | +$36 Wise (JJ), → returned | Wise statement Oct 21 |

### Corrections

| Booking | Change | Evidence |
|---|---|---|
| KJ-FU7J-273 | dates Jun 21–26 → **Jun 20–26**, price $100 → **$120** agreed; +$20 Venmo (JJ) Jun 26; **−$100 refund** (deposit returned in cash by Karen) Jun 26; → returned | Karen Jun 20/25/27; Venmo "Extra day". The $200 Venmo included the $100 deposit. |
| KJ-4RVH-390 | price $54 → **$60** agreed; its cash payment $54 → $60 | Karen Jun 27: "Genesis azul 3 días: $60" |
| KJ-GHUY-479 | active → returned (rental ended Jul 27, already paid) | booking dates |
| KJ-KBWX-724 | active → returned (rental ended May 11, already paid) | booking dates |

### Rentals added (only reported in WhatsApp)

All are status *returned*, source *whatsapp*, paid in cash to Karen.

| Booking | Rental | Bike | Price | Evidence |
|---|---|---|---|---|
| KJ-TPVY-353 | Sep 16–18 | Genesis red ("rosa") | $40 | Karen Nov 7 (name + dates + price) |
| KJ-B72R-767 | Sep 16–18 | Genesis blue | $40 | Karen Nov 7 (dates + price; **renter's name to confirm**) |
| KJ-D5NM-956 | Oct 2–9 | Yamaha | $110 | Karen Nov 7 (name + dates + price) |
| KJ-RZRR-664 | Oct 2–5 | Genesis blue | $50 | Karen Oct 3 (**name pending**) |
| KJ-VQLW-866 | Nov 2–6 | Yamaha | $80 | Karen Nov 2 (**name pending**) |

### Still open

- Name for KJ-B72R-767 (Sep 16–18, Genesis blue). Karen confirmed the
  names for KJ-RZRR-664 and KJ-VQLW-866 later on 2026-11-07; both were set in
  the app the same day. KJ-D5NM-956 is booked under a friend's name; Karen
  has the actual renter's passport (noted on the booking).
- Karen's voice note of 2026-11-07 03:29 UTC was not transcribed; it may
  mention more rentals.
- Possible extra Yamaha day around Jul 3 ("Un día más dejó la Yamaha"); not
  added, as it isn't clear which booking it belongs to.
- Two bookings for Nov 7–10 (both bikes, same renter) are real per Karen's
  Nov 6 message; left as pending until the rental happens.

---

## 2026-12-27: quick-add dates entered as the return day, and two missed rentals

**Why.** Karen reported on WhatsApp that a 7-day Yamaha rental starting Dec 27
showed in the app as coming back on Jan 10. Checking every rental she entered on
the quick-add page since November showed the same slip in most of them: the day
the moto comes back was picked as the start day, so an N-day rental sat N days
too late. Two rentals she reported in WhatsApp had never been entered, and no
commission service had been logged.

**Evidence.** Karen's WhatsApp messages (dates below) and each booking's
creation time against its start date. Email was searched for PayPal receipts and
none were found, so "who collected" follows Karen's messages.

**How.** One-off script through the admin API (logged in as JJ), dry run first,
then applied and read back. Table exports from before the change are kept
locally, outside git. Changed rows carry `[fix 2026-12-27]` in their notes.

**Effect.** All-time received revenue **$8,333 → $8,483** (+$150, the two added
rentals). No bike has overlapping rentals after the change.

### Dates corrected

| Booking | Bike | Was | Now | Evidence |
|---|---|---|---|---|
| KJ-V79R-869 | Yamaha | Jan 3–10 | **Dec 27–Jan 3**, → active | Karen Dec 27: "27/12/2026-3/01/2027", "me marca que regresa el 10 de enero" |
| KJ-UFWW-482 | Genesis blue | Nov 14–16 | **Nov 12–14**, → returned | Karen Nov 12: "Moto azul 12/11 al 14/11" |
| KJ-ALN4-848 | Genesis blue | Nov 22–29 | **Nov 15–22**, → returned | Karen Nov 15: "klik azul, una semana, ya la anoté"; the old dates clash with the Nov 27 rental below |
| KJ-JHNH-498 | Genesis blue | Nov 30–Dec 3 | **Nov 27–30**, → returned | Karen Nov 27: "Hoy renté la azul por 3 días" |
| KJ-DJYH-882 | Genesis red | Dec 13–27 | **Nov 29–Dec 13**, → returned | Karen Nov 27 and 29: two weeks from Sunday Nov 29 |

Each booking's payment date moved to the real start day. The KJ-DJYH-882
payment ($210) also changed from cash collected by Karen to **PayPal collected
by JJ** (Karen Nov 29: "Pagó por PayPal a JJ") and is marked *unverified* until
JJ checks PayPal.

### Rentals added (only reported in WhatsApp)

| Booking | Rental | Bike | Price | Evidence |
|---|---|---|---|---|
| KJ-P9E8-114 | Sep 9–13 | Yamaha | $80, cash to Karen (assumed) | Karen Nov 6 (name + dates + price) |
| KJ-3FDK-555 | Nov 8–12 | Genesis blue | $70, PayPal to JJ | Karen Nov 8 (name + dates + price); JJ confirmed receipt in the chat |

### Other changes

- KJ-GKDX-555 and KJ-E5M5-760 (Nov 7–10, both paid): pending → returned.
- Three service sales logged: prenatal massage $65 (cost $40) and spa pedicure
  $35 (cost $20) on Nov 22, braids $35 (cost $20) on Dec 24. Commission $55.

### Still open (ask Karen)

- KJ-EDFY-402 (blue, Dec 19–21, entered late on Dec 17): probably Dec 17–19.
- Entered together on Dec 10 with no WhatsApp message: KJ-BWY9-477 (Yamaha, Dec
  13–16, 3 days, $60), KJ-HT9E-754 (Yamaha, Dec 10–11, 1 day, $60) and
  KJ-BN9N-992 (blue, Dec 12–14). The two Yamaha rows look like one 3-day rental
  from Dec 10 saved twice, which would overstate revenue by $60.
- Karen Nov 27: Yamaha rented for 3 days. The app only has a website booking for
  Nov 24–Dec 1 (KJ-ENXH-587, still pending, card payment recorded).
- KJ-JNTG-458 (Yamaha, Nov 10–21, $170, still pending): recorded as cash to
  Karen, but on Nov 8 Karen asked for JJ's account details for this client.
- Karen Dec 17: "estoy rentando las dos automatic". Only the blue one is in the app.
