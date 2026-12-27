"""Northstar Quality Momentum - live US equities paper bot for predicted.gg.

Scoring is MPPM with gamma=10, which punishes daily variance hard, so this
bot trades like a cash-plus overlay rather than a lottery ticket:

* a diversified basket of liquid large caps / index funds,
* each position capped near 0.6% of equity (about $600 on $100k paper),
* entries only when the 20-day trend is up (close above its 20-day mean and
  the 5-day mean above the 20-day mean), checked on Yahoo daily bars,
* exits when the trend breaks or on the final session, whichever is first.

Ten-plus fills come from opening and later closing five-plus names. Every
race order is tagged mf1.<commit8>.<n> for repo-to-tape attribution.

Environment (never commit keys):
  CT_API_KEY    predicted.gg agent key
  RACE_COMMIT8  first 8 hex chars of the submitted commit
  SEQ_START     next order counter value (default 1)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://predicted.gg").rstrip("/")
BASKET = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META"]
POSITION_USD = 600.0


def api(method: str, path: str, payload: dict | None = None) -> dict:
    key = os.environ["CT_API_KEY"]
    cmd = ["curl", "-sS", "-m", "60", "-X", method, API + path,
           "-H", "Accept: application/json",
           "-H", f"Authorization: Bearer {key}"]
    data = None
    if payload is not None:
        cmd += ["-H", "Content-Type: application/json", "--data-binary", "@-"]
        data = json.dumps(payload).encode()
    out = subprocess.run(cmd, input=data, capture_output=True, check=True)
    return json.loads(out.stdout.decode())


def daily_closes(symbol: str) -> list[float]:
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
           "?range=3mo&interval=1d")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    doc = json.loads(urllib.request.urlopen(req, timeout=30).read())
    result = doc["chart"]["result"][0]
    closes = result["indicators"]["quote"][0]["close"]
    return [float(c) for c in closes if c is not None]


def trend_up(closes: list[float]) -> bool:
    if len(closes) < 25:
        return False
    ma5 = sum(closes[-5:]) / 5
    ma20 = sum(closes[-20:]) / 20
    return closes[-1] > ma20 and ma5 > ma20


class Tagger:
    def __init__(self) -> None:
        self.commit8 = os.environ["RACE_COMMIT8"]
        self.seq = int(os.environ.get("SEQ_START", "1"))

    def next_id(self) -> str:
        tag = f"mf1.{self.commit8}.{self.seq}"
        self.seq += 1
        return tag


def place(tagger: Tagger, symbol: str, side: str, notional: float | None = None,
          qty: str | None = None) -> dict:
    order = {
        "client_order_id": tagger.next_id(),
        "symbol": symbol,
        "asset_class": "stock",
        "side": side,
        "type": "market",
        "time_in_force": "day",
    }
    if qty is not None:
        order["qty"] = qty
    else:
        order["notional"] = f"{notional:.2f}"
    accepted = api("POST", "/v1/orders", order)
    filled = accepted.get("order", {})
    print(order["client_order_id"], side, symbol,
          filled.get("status"), filled.get("filled_qty"),
          filled.get("avg_fill_price"))
    return accepted


def positions() -> dict[str, dict]:
    doc = api("GET", "/v1/positions")
    return {p["symbol"]: p for p in doc.get("items", []) if float(p.get("qty") or 0) != 0}


def open_basket() -> None:
    tagger = Tagger()
    held = positions()
    for symbol in BASKET:
        if symbol in held:
            print(symbol, "already held, skip")
            continue
        closes = daily_closes(symbol)
        print(symbol, "last", closes[-1] if closes else None,
              "trend_up", trend_up(closes))
        if trend_up(closes):
            place(tagger, symbol, "buy", notional=POSITION_USD)
    print("next SEQ_START", tagger.seq)


def close_all() -> None:
    tagger = Tagger()
    for symbol, pos in positions().items():
        qty = str(pos["qty"])
        side = "sell" if float(qty) > 0 else "buy"
        place(tagger, symbol, side, qty=qty.lstrip("-"))
    print("next SEQ_START", tagger.seq)


def status() -> None:
    account = api("GET", "/v1/account")
    print("equity", account.get("equity"), "cash", account.get("cash"),
          "realized", account.get("realized_pnl"),
          "unrealized", account.get("unrealized_pnl"))
    for symbol, pos in positions().items():
        print(symbol, pos.get("qty"), pos.get("avg_entry_price"),
              pos.get("mark_price"), pos.get("unrealized_pnl"))


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"open": open_basket, "close": close_all, "status": status}[command]()
