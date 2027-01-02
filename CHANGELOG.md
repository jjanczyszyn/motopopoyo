# Changelog

## Unreleased

### Added
- **Daily check of Karen's WhatsApp.** Every morning a job on JJ's Mac reads
  the chat with Karen, compares what she reported with the rentals, payments and
  services in the app, and writes a short list of suggested fixes. It only
  reads; nothing is changed. Days with no new message cost nothing. (#24)
- **Beauty reviews.** Customers of Popoyo Beauty can leave a review at
  `beauty.popoyo.co/review`. New reviews wait under admin → More → **Beauty
  reviews**, where an owner publishes or hides each one; Home shows how many are
  waiting. The customer's words and stars can't be edited. (#23)
- **Log services we earn commission on.** The "New rental" page
  (`moto.popoyo.co/new`) has a **Moto / Servicio** switch. Under Servicio, Karen
  taps or types the service (massage, pedicure…), what the client paid and what
  it cost, and sees the commission before saving. She can change or delete it
  for 24 hours, like rentals. The admin has a new **Services** tab with monthly
  and all-time commission, a list and a CSV export, and Home shows the month's
  service commission. Commission is kept apart from moto revenue and the
  partner settlement. (#21)
- **Karen can change or delete her rentals for 24 hours.** The "New rental"
  page lists the rentals she added in the last 24 hours under "✏️ Tus motos".
  "Cambiar" reopens one to fix the moto, dates, price, name or paid. "Borrar"
  removes one added by mistake. After 24 hours it's locked, and changes go
  through the admin. (#17)
- **Quick "New rental" link for partners.** `moto.popoyo.co/new#t=…` opens a
  one-screen phone page: pick the start day and number of days, tap the moto,
  check the price (prefilled with the list price, editable), save. Optional
  name and "already paid (cash)". No login, no ID scan. The link can only add
  bookings and see which bikes are free; it can't read customer data or edit
  anything, still refuses double-bookings, and stops working when its secret
  is rotated. (#12)

### Changed
- **The daily check of Karen's chat reads it through Beeper, and only that
  chat.** It no longer opens WhatsApp's own database (which needed Full Disk
  Access on the Mac). It asks Beeper for the messages of the one configured
  chat and nothing else, and never sends or changes anything. (#25)
- **"New rental" page asks for both days.** Under the number of days there is
  now **"¿Qué día VUELVE?"**: picking the return day sets the days, and the
  start day stays where it is. Saving a rental that starts later than tomorrow
  first asks "¿La moto sale el …?" with **"No, sale HOY"** one tap away. Most
  rentals Karen added in Nov–Dec 2026 had the return day entered as the start
  day; the affected rentals were corrected (see `docs/data-log.md`). (#24)
- **Website bookings count as paid as soon as they're made.** Cash is counted
  on the hand-off day and collected by Karen. Electronic payments are counted
  right away but flagged "⚠ unverified" in the admin until they're checked
  against JJ's payment emails. The three unpaid website bookings were updated
  the same way. (#20)
- **Admins can soft-delete a mistaken rental after the 24 hours.** It's kept on
  record like a Borrar from the "New rental" page, with all its payments
  cancelled, and shows in the Deleted log. (#19)
- **Deleting a rental on the "New rental" page keeps it for the record.** A
  deleted rental and its payment are no longer erased: they're marked deleted
  and cancelled, hidden from the admin, and left out of every total. Bookings →
  "🗑️ Deleted log" lists them, with who deleted them and when. Unticking
  "paid" cancels the payment instead of erasing it. (#18)
- **Rentals added on the "New rental" page count as paid by default.** The
  "Ya me pagó" box starts ticked, so each saved rental records a cash payment
  collected by Karen. Untick it for a renter who hasn't paid yet. (#16)
- **The "New rental" page is now in simple Spanish** for Karen: login
  ("Nombre", "Clave", "Entrar"), "¿Qué día empieza?", "¿Cuántos días?",
  "¿Qué moto?", "¿Cuánto paga?", "Ya me pagó", "Guardar", with Spanish dates
  and plain Spanish error messages. The admin stays in English. (#15)
- **The "New rental" page now asks for the owner login** (the same username
  and password as the admin) instead of working from a secret link. The old
  link no longer works. Address: `moto.popoyo.co/new`. (#14)
- Handoff notes updated for services. (#22)
- Handoff notes updated for the quick link. (#13)

### Removed
- **Daily owner report email stopped.** The 03:00 UTC cron that emailed
  helo@popoyo.co is unscheduled; the report code stays so it can be
  re-enabled with one line in `convex/crons.ts`.

### Added
- **Usage and error log.** Admin → Activity & errors shows site visitors,
  completed bookings, a step-by-step booking funnel and every logged event,
  including failed server calls, JavaScript errors and screen crashes. No
  customer data is logged, and events are deleted after 90 days.
- **Crash screen.** If the app ever fails to render, renters see a short
  bilingual message with a Reload button instead of a blank page, and the
  crash is logged.
- **Agreed prices.** New and edited bookings take an optional "Agreed price",
  for deals made with the renter (common in low season). Such bookings are
  never re-priced automatically.
- **Overdue vs upcoming payments.** The Payments tab separates rentals that
  have started with nothing recorded from future ones, and "Mark paid" asks
  for confirmation first.
- **Data change log** (`docs/data-log.md`): every hand-made production data
  change, with evidence and method. First entry: the 2026-11-07 back-fill of
  Jun–Nov rentals and payments (+$680 revenue: 5 rentals added from WhatsApp,
  6 payments recorded, 4 prices corrected, 1 deposit refund, 3 stale bookings
  closed).
- **All-time totals lead the dashboard.** A card above the period stats shows
  total revenue since the first rental, what JJ and Karen have each earned
  (with their effective share %) versus what each has physically collected,
  and the balance outstanding between them — tap it to jump straight to
  Partner settlement. The per-month settlement card is now labelled with its
  month so the two can't be confused.
- **One-tap payment recording.** Bookings and Payments now show a green
  "Mark paid · $X" button that records the whole outstanding balance as
  received on the rental's **start date**, using the booking's own payment
  method and that method's default collector. Anything unusual (part payment,
  different method or date) is a second tap away via "Custom…" / "Edit". The
  giant "+ Record payment for…" `<select>` is gone, replaced by an "Awaiting
  payment" list.
- **Mobile-first admin.** Phones get a fixed bottom tab bar (Home, Bookings,
  Payments, Motos, More) instead of a 9-tab horizontal scroller whose active
  tab could start off-screen; a floating "+ New booking" button in thumb
  reach; collapsible booking filters; card layouts instead of side-scrolling
  tables in Payments, Settlement and Settings; and full-screen modal sheets
  with a sticky footer action. Fields are 16px on touch (iOS no longer zooms
  the page on focus) and every control is at least a 44px tap target.
- **End-to-end tests** (Playwright, desktop + iPhone viewports) running in CI
  on every PR — public site pricing and review dates, admin login gate, touch
  target sizing, and no-horizontal-overflow checks. Signed-in admin specs run
  when `E2E_ADMIN_USER` / `E2E_ADMIN_PASSWORD` are set.

### Changed
- **Data log and handoff updated.** Renter names Karen confirmed later on
  2026-11-07 are recorded in `docs/data-log.md`, and `handoff.md` reflects
  this session's work and next steps.
- **CI no longer needs a Convex secret.** The generated Convex types
  (`convex/_generated`) are now committed, as Convex recommends, so typecheck
  and tests run on a clean checkout without a deploy key.

### Fixed
- **No more double-bookings.** The server now refuses a bike that is already
  booked or blocked for maintenance on any of the requested days, for renters
  and admins alike; renters get a translated "that bike was just booked"
  message and go back to pick dates. The site's availability check also
  respects maintenance days now.
- **Booking edits keep their price.** Changing dates re-prices from the
  booking's own daily rate instead of the current season's.
- **Cancelling or editing a booking needs an admin login.** `cancel`,
  `setDelivery`, `attachDoc` and `attachSignature` were open to anyone with a
  booking ID.
- **Overpayments are visible.** Bookings show "+$X credit" when more was
  received than the total, and the pay-status column is on by default.
- **Suspicious scanned names are flagged** ("Check name") instead of being
  saved silently, e.g. an ID-card heading read as the renter's name.
- **"Mark paid" on a future booking** is dated today, not in the future.
- The admin ignored hash changes, so browser Back/Forward and deep links like
  `/admin#settings` left the URL and the visible section out of sync — with no
  browser chrome in PWA standalone mode there was no way back.
- The cookie-consent banner is no longer shown on `/admin`; it is fixed to the
  bottom of the screen, directly on top of the new tab bar.
- Clearing a motorcycle's per-bike daily rate silently did nothing (an
  `undefined` field can't be distinguished from "not editing it"), so a bike
  could never be returned to the global rate.
- Saving only one partner's share percentage skipped validation entirely,
  allowing a 80/30 split that doesn't add up to 100%.
- Balance arithmetic now lives in `convex/lib/balance.ts` and is shared by the
  booking list and the payment writer, so the amount on the button is always
  the amount recorded; cent-rounding stops a booking sitting at an
  unclearable $0.004.

### Security

- Updated the Vite dev server to 6.4.6 (and Vitest to 3.2) to close an actively exploited remote code execution flaw (GHSA-p4f5-76q4-ffq7). It affected development machines running the server on the network, not the live site.

## Season pricing + review dates

### Added
- **Seasonal pricing.** The `config` row now carries a high-season and a
  low-season price list, switchable from admin → Settings → Season pricing.
  High season is $20/day ($120/week, $450/month); low season is $18/day
  ($108/week, $405/month) — the same proportional discounts (a week bills as
  6 days, a month as 22.5 days). Editing a daily rate re-derives the weekly
  and monthly rates unless they are overridden by hand.
- **Google Places review sync.** `reviews.refresh` (daily cron) now calls the
  Places API (New) and upserts reviews by review id, storing Google's exact
  `publishTime`. Activates once `GOOGLE_PLACES_API_KEY` and `GOOGLE_PLACE_ID`
  are set in the Convex environment; a no-op otherwise.

- New 5-star Google review (Franziska Koch, May 2026) added to the seed.

### Changed
- Reviews on the home page show the **real publication date** (e.g.
  "30 April 2026", localised) instead of a hard-coded "4 days ago" string that
  froze at capture time. Seeded reviews carry the date they were actually
  posted, and the carousel sorts newest-first by that date.

### Removed
- The unused fake-review seed (`reviews.ensureSeeded`) and the unauthenticated
  public `reviews.upsertMany` mutation, which is now internal-only.
