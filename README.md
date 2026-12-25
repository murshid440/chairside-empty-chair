# Chairside: The Empty Chair That Panics Politely 🪑

**Admiral Holiday Pi Bake Off entry** — Most Useful Robot or Device / Grand Prize hopeful.

A barbershop chair with feelings. When the phone rings out, the chair panics
politely, drafts a kind text-back, and then — crucially — does nothing until a
human approves it. Booking confirmed? It buzzes. Fully booked? Smug. Quiet
spell? Droopy, and it suggests asking for a review.

No camera. No microphone. No customer data. It reacts only to consented
business events, and `sends_without_approval` is hard-coded `False`.

## Why
Independent barbers lose bookings to missed calls while their hands are busy.
Chairside is the edge-device companion from Cloudexco's missed-enquiry work:
the fun face of a serious rule — AI drafts, humans approve, nothing sends itself.

## Run it anywhere (30 seconds)
```bash
docker build -t chairside .
docker run -p 8080:8080 chairside
# open http://localhost:8080 — tap events, approve/reject drafts
```
No Docker? `python3 app/chairside.py` (stdlib only, zero dependencies).

## Run it on Admiral
1. Sign up free at https://app.admrl.co (5 devices, no card).
2. Enrol your Pi / Jetson / Rockchip / x86_64 PC as a device.
3. Point Admiral at this repo — the `Dockerfile` is the whole project.
4. Push a change (try editing a face in `app/chairside.py`): the device
   updates over the air, health-checks `/health`, and rolls itself back
   if the new version fails to boot. That rollback is the party trick in the demo.

## Events
`booking_confirmed` · `missed_call` · `walk_in_queue` · `quiet_spell` ·
`fully_booked` · `no_show` — POST `/event/<name>`, then `/decide/true|false`.
`GET /state` returns mood, ASCII face, message and pending draft as JSON,
ready to drive an LED matrix / servo companion in hardware v2.

## Security/privacy
Demo only: no auth, so run on trusted LAN/Admiral device only, never expose
`/event` or `/decide` publicly. No customer data is accepted or stored;
event names only, log capped at 50. Production would add signed webhooks,
auth, and rate limits before any real messaging integration.

## Tests
```bash
python3 -m pytest tests/ -q   # or run the three asserts by hand
```

## Why it should win
- **Weird:** a chair with feelings, panicking politely.
- **Useful:** missed-call drafts with a hard human-approval gate.
- **Admiral-native:** one Dockerfile, `/health` check, OTA update + automatic
  rollback demo — the exact party trick Admiral exists for.
- **Private by design:** no camera, mic, or customer data.

Hardware v2 (Jetson/Pi): `/state` JSON drives LED matrix face + servo lean;
events arrive from the shop's existing booking/phone webhooks.

Built by Murshidul haqu (Leicester, UK) — AI agent developer, Cloudexco.
AI coding tools were used, as the rules cheerfully allow. MIT licence.
