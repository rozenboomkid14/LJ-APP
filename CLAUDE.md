# L&J Transport app: read this first

This repo is L&J Transport's copy of the Vanderbeek shop app (`rozenboomkid14/shop-app`), started
2026-12-13. L&J is Caleb's car, truck and trailer rental business. It is being reworked for rentals.
Everything below the line is the Vanderbeek notes it was copied from: still accurate for how the
code works, but not for where L&J's pieces live.

Rules Caleb set for L&J:
- **Kept separate from Vanderbeek.** L&J has its own Supabase project, logins, customers, billing and
  paperwork. Never point this app at Vanderbeek's project (`spafeayjscsmfyqcctrh`).
- **One link to Vanderbeek, read-only:** Vanderbeek's schedule may show L&J vans, with only the van number
  and when it goes out and comes back. No driver, customer, destination or money leaves L&J.

Where L&J's pieces live:
- Database, logins, files: Supabase project `lj-transport`, id `kghpyzmhvmenpoaqzwpr`, us-east-2. Its
  structure was copied from Vanderbeek's migration history (everything except the weekly backup job and
  backup key, and the two test-number resets), so all the Vanderbeek tables and rules exist here too.
- Edge functions: `employees` (same as Vanderbeek) and `van-schedule` (below). No `backup` function or
  weekly backup job yet, so the Backups part of Account won't work until that's set up.
- First admin: the app shows the first-time setup screen; the one-time setup code was given to Caleb.
- Tests: `tests/` now point at `kghpyzmhvmenpoaqzwpr`. `tests/smoke11.py` covers the Vans page.

Vans and the link to Vanderbeek:
- Tables `vans` (van_number, description, plate, vin, active, notes) and `van_trips` (van_id, out_at,
  back_at, notes, created_by). A van can't have overlapping trips (trigger `private.van_trips_no_overlap`).
  Everyone active can read and add trips; only admin/office manage vans; techs delete only their own trips.
- Page `#vans` (`viewVans` in app.js) lists Out now, Coming up and the vans.
- Edge function `van-schedule` (verify_jwt off, checks the caller itself): Vanderbeek's app POSTs
  `{from, to}` with its own employee's access token. The function asks Vanderbeek's project whether that
  token belongs to an active Vanderbeek employee, then returns only `{van, out, back}` per trip. Keep it
  that way: never add customer, driver, destination, notes or money fields to its answer.

Rentals (built 2026-12-14; admin and office only, techs see none of it):
- Fleet (`vans`) holds vans, trailers and trucks (`kind`), each with `day_rate` and `week_rate`. Page `#vans` is
  titled Fleet. Only `kind = 'van'` goes to Vanderbeek through `van-schedule`.
- `rentals` (ids from 1001): customer, unit, out/back, `rate_type` day or week, `qty`, `rate`, deposit, miles out
  and back, checked out/in by and when, `invoice_id`. Status: reserved, out, returned, cancelled.
  Trigger `private.rentals_sync_trip` keeps one `van_trips` row per rental (so it is on the schedule and can't
  double-book); `private.van_trips_guard` stops anyone editing that trip directly.
- `create_rental_invoice(p_rental_id)` makes the invoice (line kind `rental`); voiding it frees the rental
  (`private.invoices_void_rental`). Rental lines count in the reports' Parts totals for now.
- Files, all private buckets, staff only: `rental-photos` (`rental_photos`, stage before/after), `paperwork`
  (`invoice_files`, kind agreement/other, shown on the invoice and on its rental), `customer-files`
  (`customer_files` kind license, plus `customer_licenses` number/state/expiry, shown on the customer page).
- Extra charges (2026-12-14): `rental_charges` (rental_id, description, qty, amount, taxable; amount may be negative
  for a discount). `create_rental_invoice` adds them as invoice lines of kind `other`, shown as "Extra charges" on the
  invoice. `private.rental_charges_guard` locks them once the rental has a live invoice (void it to change them).
  Panel `chargesPanel` on the rental page.
- Pages: `#rentals` (`viewRentals`), `#rental-ID` (`viewRental`: check out, check in, photos, make invoice).
  Code is the block from `/* Fleet: the units` to `const ROUTES` in app.js.
- Tests: `tests/smoke11.py` (Fleet), `tests/smoke13.py` (rentals, photos, paperwork, licenses, tech limits).

Brand (2026-12-13): `brand/logo.*` is L&J's block flag logo Caleb picked (full color: top bar, side menu,
sign-in, printouts); `brand/logo-white.*` has white lettering for dark backgrounds (not used in the app now);
the `.svg` files are the vector masters. `icons/` are L&J too. The sign-in screen has no photo, just the logo
over the form.

Look for L&J ("Daylight", picked by Caleb 2026-12-13; same layout as Vanderbeek, different colors): white top
bar with the full-color logo and dark text, red stripe under it, charcoal panel heading bars, buttons and
dashboard band, US flag red `#B31942` for accents, neutral grays. The navy variables were renamed:
`--bar` (#1C1F23, darkest charcoal), `--brand` (#2E3238), `--brand-tint`. The white top bar is the
"Light top bar" block at the end of the second `<style>` in index.html. The "Look" section further down
describes Vanderbeek's navy colors, not L&J's.

What L&J uses (trimmed 2026-12-14 at Caleb's request): Schedule (start page, `viewFleetSchedule`: one row per
unit, one column per day, tap an empty day to book), Rentals, Invoices, Customers (`viewCustomer` rewritten:
contact, license, rentals, invoices), Fleet and Account. No employees for now, so no time clock, employees,
work orders, parts orders, inventory, scan, vault, notes, reports, sales, bills or import. Their code is still in
app.js from Vanderbeek, but `ROUTES` leaves them out so they can't be opened; old links fall back to Schedule.
Account hides the shop-only settings (labor, payroll, markup chart, backups, check printing).
Tests: only `tests/smoke11.py` and `tests/smoke13.py` apply; the Vanderbeek smoke3 to smoke10 were removed.

Still to do:
- Tests use `tests/sample.jpg` as their sample photo.
- Domain: `landjtransport.com` (`CNAME` file), DNS at Squarespace, served by GitHub Pages from `main`.

---

# Notes for Claude: how this app is put together and how to fix it

Caleb owns Vanderbeek Truck Accessories (Oskaloosa, Iowa). This app replaces QuickBooks Desktop
(inventory, billing, customers) and Google Calendar (scheduling) for the shop. About 8 people use it,
mostly on iPads. Caleb tests; Claude writes the code. Read this file first when you pick the work up in
a new chat, then README.md for what each feature does.

## Where everything lives

| Piece | Where |
|---|---|
| Code | GitHub `rozenboomkid14/shop-app`, branch `main`. Public repo. |
| Website | GitHub Pages from `main`, custom domain `vanderbeekteam.com` (`CNAME` file). DNS is at Squarespace. No build step: what's in the repo is what's served. |
| Database, logins, files | Supabase project `shop-software`, id `spafeayjscsmfyqcctrh`, region us-east-2. Use the Supabase connector (execute_sql, apply_migration, deploy_edge_function, get_advisors). |
| Server code | Supabase edge functions in `supabase/functions/`: `employees` (bootstrap, create, set_password, update logins) and `backup` (zip of CSVs). Both deploy with verify_jwt off and check the caller themselves. |
| File storage | Supabase buckets, all private: `wo-photos`, `notes` (one folder per user), `backups`, `vault`. |
| Tests | `tests/`. See Testing below. |

The cloud workspace's shell usually can't reach supabase.co or vanderbeekteam.com. Use the Supabase
connector for the database and WebFetch for the live site.

## Front end

- `index.html`: all the CSS plus the page shell (top bar `#topbar` with links `#hnav`, slide-out menu
  `#side`, bottom tab bar `#tabbar` under 1000px wide).
- `app.js`: one big function, plain JavaScript, no framework. Hash routes: `ROUTES` near the bottom maps
  `#name` to a `viewX()` function. `NAV()` is the full menu, `HNAV()` the top-bar links (priority 1 shows
  from 1000px, 2 from 1240px, 3 from 1600px), `STAFF_ONLY` lists routes techs can't open, `navGroup()`
  says which menu item lights up.
- `config.js`: Supabase URL and the publishable key (fine to be public; RLS protects the data).
- `vendor/`: supabase-js, JsBarcode, html5-qrcode, PapaParse, Lucide icons (`vendor/icons.js` holds only
  the icons the app uses).
- Helpers worth knowing in `app.js`: `q` (query wrapper), `guard`, `busy`, `openDialog`/`closeDialog`/
  `confirmBox`, `money`, `esc`, `icon`, `store` (localStorage, prefix `shop.`), `fmtDate`, `todayStr`,
  `pickCustomer`, `pickItem`, `cameraScan`, `printDoc` (all letter-size printouts), `download`, `makeZip`,
  `isStaff`/`isAdmin`, `live` (realtime).

## Look ("Flag fleet", picked by Caleb on 2026-12-12)

Navy `#1B2259` top bar with a 4px red `#C5090E` stripe under it. Panels have navy `#262B5C` heading bars;
sections inside a document (`.sheet`) keep light gray bars. Square corners (`--r: 2px`), flat buttons.
Fonts are hosted in `fonts/`: Big Shoulders (`--disp`, headings and big numbers) and IBM Plex Sans
(`--sans` for reading, `--cond` = the same file pinned narrower for buttons, labels, job cards).
Caleb dislikes anything that looks like generic AI design: no gradients, rounded bubbles, emoji, or
decoration that doesn't mean something. Write screen text in plain shop words.

## People and permissions

`profiles.role` is `admin`, `office` or `tech`. Database helpers: `private.is_active()`,
`private.is_staff()` (admin or office), `private.is_admin()`. Every table has row-level security.

Rules Caleb set; keep them true in both the app and the database:
- Techs never see money the shop is owed or owes: invoices, payments, vendor bills, parts orders,
  special orders, the money reports, Customers, Sales, Receiving. The report functions return no rows
  unless `private.is_staff()`.
- Only admin and office see who's clocked in, timesheets and hours; techs see their own.
- My notes are private to their owner and are left out of backups and exports.
- Vault: anyone can add or edit, but only the vault checker (`profiles.vault_verifier`, Caleb alone,
  not every admin) can mark an entry verified. When anyone else changes a verified entry or its part
  numbers, fits or files, the database puts it back to unverified. Flags need a reason and stay until the
  checker verifies or clears them. Techs can delete only their own unverified entries.

Secrets: the service role key lives only inside edge functions. The backup key is in Supabase Vault
(`backup_key`); the app shows it only to an admin inside the Google Drive setup dialog. Never put either
in this repo or in chat.

## Changing the database

- Make changes with `apply_migration`, one named migration per change. Avoid `DROP` on anything that
  holds data. The migration history is in `supabase_migrations.schema_migrations` (read the
  `statements` column to see past SQL).
- Test permissions inside a `do $$ ... $$` block: `set local role authenticated`, set
  `request.jwt.claims` to a real profile id with the role you want, run the checks, then
  `raise exception 'RESULTS ...'` so everything rolls back and you read the results from the error.
- Sequences (invoice, work order, customer numbers) don't roll back. If a test used numbers, put them
  back with `setval` in a small migration.
- Run `get_advisors` (security) after changes. Expected warnings: intentional SECURITY DEFINER
  functions, leaked-password protection, unused indexes.
- Vault tables: `vault_entries` (kind part/diagram/fix/procedure, status unverified/verified/flagged,
  `fts` search column), `vault_numbers` (part numbers, `norm` = letters and digits only), `vault_fits`
  (years, make, model, engine, optional unit), `vault_files` (photos and PDFs in the `vault` bucket) and
  `vault_changes` (history, written only by triggers, kept after an entry is deleted). The status rules live
  in `private.vault_entries_before()` and `private.vault_child_changed()`; search is `vault_search()`.
- New tables here don't get grants automatically: add `grant select, insert, update, delete ... to
  authenticated` (and `grant execute` on new functions) or the app gets "permission denied".

## Testing

`tests/` has Playwright smoke tests that run the real `index.html`/`app.js` against a fake Supabase
(each script serves the repo on its own port and answers the API calls itself), so nothing touches
live data.

```
pip install playwright        # uses Chrome at /usr/bin/google-chrome; set CHROME=... to change
python3 tests/smoke3.py       # every page at iPad and phone sizes, schedule dragging, time and job clocks, payroll CSV
python3 tests/smoke4.py       # estimates, invoices, payments, printing
python3 tests/smoke5.py       # markup chart, repricing, backups, saved jobs, QuickBooks open balances
python3 tests/smoke6.py       # needs done list, schedule "Just me" and full screen
python3 tests/smoke7.py       # counter sale, sales receipts, billing address, printouts
python3 tests/smoke8.py       # receiving, quarterly sales, what techs can't see
python3 tests/smoke9.py       # My notes (typing, drawing, photos)
python3 tests/smoke10.py      # Vault: search, entries, photo zoom, add/edit, verify and flag, tech limits
python3 tests/shots.py home,schedule ipad,phone   # screenshots into tests/out/; ROLE=tech for a tech
```

Each prints `ERRORS: none` when it passes. Run them all before pushing, and look at screenshots after
any change to the look.

## Putting a fix live

```
git pull --ff-only origin main    # Caleb's GitHub Pages settings sometimes add commits
git add -A && git commit -m "..." && git push origin main
```

GitHub Pages is usually live within a couple of minutes. iPads may need a reload to drop the old files.

## Backups

- Weekly: pg_cron job `weekly-backup` (`0 8 * * 0`, Sunday 2 AM Central) calls the `backup` function,
  which saves `backups/shop-data-YYYY-MM-DD.zip` (CSVs of every table except notes) and keeps the newest 12.
- Admin can click Back up now (Account, Backups) and set up a Google Drive copy with an Apps Script the
  app writes out.
- The zip holds data, not the database structure. If the Supabase project were ever lost, rebuild the
  structure from the migration history first, then load the CSVs.

## Open items (as of 2026-12-13)

- Supabase is on the Free plan: it pauses after a week with no use and has no daily backups. Pro
  ($25/month) fixes both. Recommended, not done.
- Card payments are recorded, not processed. Caleb uses Square and is weighing other processors.
- L&J Transport (Caleb's car, truck and trailer rental business) may get its own copy of this app later.
- Vault phase 2 (planned with Caleb): AI answers that use only what's in the vault and show their
  sources, AI reading of uploaded photos and PDFs (a tech confirms every number before it saves), and a
  galaxy view of entries by category (3D, with a switch to 2D when it gets crowded). Caleb is adding the
  Claude API key as the edge function secret `ANTHROPIC_API_KEY`; meaning-based search can use Supabase's
  built-in `gte-small` model, so no second key. Phase 3: links to units, inventory and work orders, and a
  "what was the fix?" prompt when a work order closes.
