#!/usr/bin/env python3
"""Daily partner-inbox check: read the one chat with the business partner
through the local Beeper API, compare what she reported with what is in
production, and write a short list of suggested work. It only reads: nothing is
sent or changed in the chat or in Convex.

Runs on the owner's Mac (Beeper Desktop serves the API on localhost). No model
is called on days with no new message from the partner.

Chat access is pinned: the only Beeper request this script can make is
`GET /v1/chats/<the configured chat>/messages`. It never lists, searches or
opens any other chat, and never writes.

Local config (never in git): ~/Library/Application Support/popoyo-moto/partner-inbox/config.json
    {"beeper_chat_id": "<chat id>", "beeper_token": "<optional read-only token>"}
Without `beeper_token` it uses BEEPER_ACCESS_TOKEN (environment, else the env
block of ~/.claude/settings.json).
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HOME = Path.home()
STATE_DIR = HOME / "Library/Application Support/popoyo-moto/partner-inbox"
BEEPER_URL = "http://localhost:23373"
PROD = "tough-meadowlark-233"
NICARAGUA = dt.timezone(dt.timedelta(hours=-6))
CONTEXT_DAYS = 14  # earlier messages shown to the model as background
DATA_DAYS = 120  # how far back rentals are compared
MEDIA = {"IMAGE": "photo", "VIDEO": "video", "VOICE": "voice note (not transcribed)",
         "AUDIO": "voice note (not transcribed)", "FILE": "document", "STICKER": "sticker", "LOCATION": "location"}
# Kept out of what the model sees: ID scans, OCR text, signatures, phone numbers.
RES_FIELDS = ("code", "status", "bikeId", "startDate", "endDate", "days", "totalUSD",
              "source", "docFirstName", "docLastName", "notes", "payMethod", "createdAt")

PROMPT = """You help JJ run a small motorbike rental in Popoyo, Nicaragua with her partner Karen.
Karen reports rentals, payments and commission services to JJ over WhatsApp (in Spanish) and also
enters them herself in the app. Below are the recent WhatsApp messages (lines marked NEW arrived
since the last check; the others are background) and the current production data.

Write a short report in English for JJ: the work that needs to happen because of the NEW messages.
For each item give the evidence (date and a short quote), what is in the system now (booking code),
and the exact change you suggest. Look for:
- a rental, payment or service Karen mentions that is missing from the data;
- a mismatch in dates, bike, price, who collected the money or how it was paid. A known slip: the
  return day entered as the start day, so the rental sits N days too late for an N-day rental;
- duplicates, overlapping rentals on one bike, past rentals still not marked returned;
- direct questions or requests from Karen that JJ has not answered;
- photos or voice notes that may carry details nobody has read.
Suggest only. Say plainly when something is unclear and what to ask Karen. If nothing needs doing,
say so in one line. Start with a one-line summary. No preamble. Use customer names only where
needed to tell rentals apart.
"""


def log(msg: str) -> None:
    print(f"{dt.datetime.now().isoformat(timespec='seconds')} {msg}", flush=True)


def format_message(sent: dt.datetime, from_me: bool, kind: str, text: str | None, is_new: bool) -> str:
    """One chat line: Nicaragua time, speaker, media marker and text (a photo's caption is its text)."""
    parts = []
    if kind in MEDIA:
        parts.append(f"[{MEDIA[kind]}]")
    if text and text.strip():
        plain = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", text)))  # Beeper sends rich text
        parts.append(" / ".join(line.strip() for line in plain.split("\n") if line.strip()))
    body = " ".join(parts) or "[no text]"
    stamp = sent.astimezone(NICARAGUA).strftime("%Y-%m-%d %H:%M")
    return f"{'NEW ' if is_new else '    '}{stamp} {'JJ' if from_me else 'Karen'}: {body}"


def messages_url(chat_id: str, cursor: str | None = None) -> str:
    """The one Beeper URL this script is allowed to request."""
    if not chat_id or "/" in chat_id or "?" in chat_id:
        raise ValueError("bad chat id")
    url = f"{BEEPER_URL}/v1/chats/{urllib.parse.quote(chat_id, safe='')}/messages"
    return url + (f"?cursor={urllib.parse.quote(cursor, safe='')}&direction=before" if cursor else "")


def parse_messages(items: list[dict], chat_id: str) -> list[dict]:
    """Keep real messages of the pinned chat; drop reactions and hidden or deleted events."""
    out = []
    for m in items:
        if m.get("chatID") != chat_id:
            raise SystemExit("Beeper returned a message from another chat; stopping.")
        if m.get("type") == "REACTION" or m.get("isHidden") or m.get("isDeleted"):
            continue
        out.append({"sort": int(m["sortKey"]), "from_me": bool(m.get("isSender")), "kind": m.get("type", "TEXT"),
                    "text": m.get("text"),
                    "sent": dt.datetime.fromisoformat(m["timestamp"].replace("Z", "+00:00"))})
    return out


def beeper_token(cfg: dict) -> str:
    token = cfg.get("beeper_token") or os.environ.get("BEEPER_ACCESS_TOKEN")
    if not token:
        settings = HOME / ".claude/settings.json"
        token = json.loads(settings.read_text()).get("env", {}).get("BEEPER_ACCESS_TOKEN") if settings.exists() else None
    if not token:
        raise SystemExit("No Beeper token: set beeper_token in config.json or BEEPER_ACCESS_TOKEN.")
    return token


def read_chat(chat_id: str, token: str, since: dt.datetime) -> list[dict]:
    """Messages of the pinned chat since `since`, oldest first. GET only."""
    out: list[dict] = []
    cursor = None
    for _ in range(40):  # 20 messages a page
        req = urllib.request.Request(messages_url(chat_id, cursor), headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=30) as f:
            page = json.load(f)
        got = parse_messages(page.get("items", []), chat_id)
        out += got
        cursor = page.get("oldestCursor")
        if not page.get("hasMore") or not cursor or any(m["sent"] < since for m in got):
            break
    return sorted((m for m in out if m["sent"] >= since), key=lambda m: m["sort"])


def new_from_partner(messages: list[dict], last_seen: int) -> list[dict]:
    return [m for m in messages if m["sort"] > last_seen and not m["from_me"]]


def trim_reservations(rows: list[dict], bikes: dict[str, str], since_iso: str) -> list[dict]:
    out = []
    for r in rows:
        if r.get("endDate", "") < since_iso:
            continue
        slim = {k: r[k] for k in RES_FIELDS if k in r}
        slim["bike"] = bikes.get(r.get("bikeId", ""), "?")
        slim.pop("bikeId", None)
        slim["deleted"] = "deletedAt" in r
        slim["_id"] = r["_id"]
        out.append(slim)
    return sorted(out, key=lambda r: r["startDate"])


def prod_env() -> dict:
    env = dict(os.environ)
    env["PATH"] = f"/opt/homebrew/bin:{HOME}/.local/bin:/usr/local/bin:" + env.get("PATH", "/usr/bin:/bin")
    for line in (REPO / ".env.prod.local").read_text().splitlines():
        if line.startswith("CONVEX_DEPLOY_KEY="):
            env["CONVEX_DEPLOY_KEY"] = line.split("=", 1)[1].strip()
    return env


def convex_table(table: str, env: dict) -> list[dict]:
    r = subprocess.run(["npx", "convex", "data", table, "--limit", "1000", "--format", "jsonArray"],
                       cwd=REPO, env=env, capture_output=True, text=True, timeout=180)
    if r.returncode:
        raise SystemExit(f"convex data {table} failed: {r.stderr[-400:]}")
    return json.loads(r.stdout) if r.stdout.strip().startswith("[") else []


def production_snapshot() -> dict:
    env = prod_env()
    dash = subprocess.run(["npx", "convex", "dashboard", "--no-open"], cwd=REPO, env=env,
                          capture_output=True, text=True, timeout=120).stdout
    if PROD not in dash:  # the CLI silently falls back to dev; never compare against that
        raise SystemExit(f"Not pointed at production ({PROD}); refusing to continue.")
    bikes = {b["_id"]: f"{b.get('name', '')} {b.get('color', '')}".strip() for b in convex_table("bikes", env)}
    since = (dt.date.today() - dt.timedelta(days=DATA_DAYS)).isoformat()
    res = trim_reservations(convex_table("reservations", env), bikes, since)
    ids = {r["_id"]: r["code"] for r in res}
    pays = [{"booking": ids[p["reservationId"]], "amount": p.get("amount"), "method": p.get("method"),
             "collectedBy": p.get("collectedBy"), "status": p.get("status")}
            for p in convex_table("payments", env) if p.get("reservationId") in ids and "deletedAt" not in p]
    for r in res:
        r.pop("_id")
    services = [{k: s.get(k) for k in ("serviceName", "date", "priceUSD", "costUSD", "addedBy")}
                for s in convex_table("serviceSales", env) if "deletedAt" not in s and s.get("date", "") >= since]
    return {"rentals": res, "payments": pays, "serviceSales": services}


def ask_model(prompt: str) -> str:
    # Use the Claude plan login: drop any API key from the environment and skip
    # the user-level settings, whose env block would put one back.
    env = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}
    env["PATH"] = f"{HOME}/.local/bin:/opt/homebrew/bin:" + env.get("PATH", "/usr/bin:/bin")
    r = subprocess.run(
        ["claude", "-p", "--model", "sonnet", "--tools", "", "--strict-mcp-config",
         "--no-session-persistence", "--setting-sources", "project,local"],
        input=prompt, capture_output=True, text=True, timeout=600, cwd=STATE_DIR, env=env)
    if r.returncode or not r.stdout.strip():
        raise SystemExit(f"claude failed: {(r.stderr or r.stdout)[-400:]}")
    return r.stdout.strip()


def notify(text: str) -> None:
    subprocess.run(["osascript", "-e", f'display notification {json.dumps(text)} with title "Moto: Karen inbox"'],
                   capture_output=True)


def main() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    (STATE_DIR / "reports").mkdir(exist_ok=True)
    cfg = json.loads((STATE_DIR / "config.json").read_text())
    state_file = STATE_DIR / "state.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    last_seen = int(state.get("last_seen_sort", 0))
    force = "--force" in sys.argv
    token = beeper_token(cfg)
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=CONTEXT_DAYS)

    try:
        messages = read_chat(cfg["beeper_chat_id"], token, since)
    except urllib.error.URLError:  # Beeper Desktop serves the API; start it and try once more
        subprocess.run(["open", "-g", "-a", "Beeper Desktop"], capture_output=True)
        time.sleep(90)
        try:
            messages = read_chat(cfg["beeper_chat_id"], token, since)
        except urllib.error.URLError as e:
            notify("Can't reach Beeper. Open Beeper Desktop and check its API is on.")
            raise SystemExit(f"Beeper API not reachable: {e}")
    fresh = new_from_partner(messages, last_seen)
    if not fresh and not force:
        log("no new messages from the partner; nothing to do")
        return
    first_new = min((m["sort"] for m in fresh), default=None)
    chat = "\n".join(format_message(m["sent"], m["from_me"], m["kind"], m["text"],
                                    first_new is not None and m["sort"] >= first_new) for m in messages)
    data = production_snapshot()
    today = dt.datetime.now(NICARAGUA).date().isoformat()
    report = ask_model(f"{PROMPT}\nToday in Nicaragua: {today}\n\n## WhatsApp\n{chat}\n\n"
                       f"## Production data (JSON)\n{json.dumps(data, ensure_ascii=False)}\n")
    out = STATE_DIR / "reports" / f"{dt.date.today().isoformat()}.md"
    out.write_text(f"# Karen inbox check, {dt.date.today().isoformat()}\n\n"
                   f"{len(fresh)} new message(s) from Karen.\n\n{report}\n")
    if messages:
        state["last_seen_sort"] = max(m["sort"] for m in messages)
    state["last_report"] = str(out)
    state_file.write_text(json.dumps(state))
    notify(f"{len(fresh)} new message(s). Report: {out.name}")
    log(f"report written: {out}")


if __name__ == "__main__":
    main()
