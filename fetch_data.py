"""Download every indicator, save it to data/, and log the run.

Run by the scheduled GitHub Action (.github/workflows/refresh.yml) and runnable by hand:
    python fetch_data.py

Outputs
  data/<series_id>.csv     date,value
  data/metadata.json       last successful refresh time + latest observation per series
  data/refresh_log.csv     one row per series per run (the audit trail)

If a source fails, the previous file for that series is kept and the failure is logged.
The run counts as successful only when every series downloads; the
"last successful refresh" time moves only then.
"""

from __future__ import annotations

import io
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from series_config import SAMPLE_START, SERIES

DATA_DIR = Path(__file__).parent / "data"
META_PATH = DATA_DIR / "metadata.json"
LOG_PATH = DATA_DIR / "refresh_log.csv"
HEADERS = {"User-Agent": "india-macro-dashboard/1.0 (class project; GitHub Actions)"}
TIMEOUT = 60


# ---------- HTTP ----------

def get(url: str, headers: dict | None = None, tries: int = 3) -> requests.Response:
    last_err = None
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, headers={**HEADERS, **(headers or {})}, timeout=TIMEOUT)
            r.raise_for_status()
            return r
        except Exception as err:  # noqa: BLE001
            last_err = err
            time.sleep(3 * attempt)
    raise RuntimeError(f"GET failed after {tries} tries: {url} ({last_err})")


# ---------- Parsers ----------

def parse_period(p: str) -> pd.Timestamp:
    """IMF periods look like 2026-M09, 2026M09, 2026-09 or 2026."""
    p = str(p).strip()
    m = re.match(r"^(\d{4})-?M?(\d{1,2})$", p)
    if m:
        return pd.Timestamp(int(m.group(1)), int(m.group(2)), 1)
    m = re.match(r"^(\d{4})-?Q(\d)$", p)
    if m:
        return pd.Timestamp(int(m.group(1)), 3 * int(m.group(2)) - 2, 1)
    return pd.Timestamp(p)


def fetch_fred(code: str) -> pd.DataFrame:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={code}&cosd={SAMPLE_START}"
    df = pd.read_csv(io.StringIO(get(url).text))
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")  # FRED uses "." for missing
    return df.dropna()


def fetch_imf_sdmx(code: str) -> pd.DataFrame:
    flow, key = code.split("/", 1)
    url = f"https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.STA/{flow}/+/{key}"
    # 1) SDMX-CSV
    try:
        r = get(url, {"Accept": "application/vnd.sdmx.data+csv;version=2.0.0"})
        raw = pd.read_csv(io.StringIO(r.text))
        if {"TIME_PERIOD", "OBS_VALUE"} <= set(raw.columns):
            df = pd.DataFrame({
                "date": raw["TIME_PERIOD"].map(parse_period),
                "value": pd.to_numeric(raw["OBS_VALUE"], errors="coerce"),
            })
            return df.dropna().sort_values("date")
    except Exception as err:  # noqa: BLE001
        print(f"    SDMX-CSV failed ({err}); trying SDMX-JSON")
    # 2) SDMX-JSON
    r = get(url, {"Accept": "application/vnd.sdmx.data+json;version=2.0.0"})
    js = r.json()
    data = js.get("data", js)
    structures = data.get("structures") or [data.get("structure")]
    obs_dims = structures[0]["dimensions"]["observation"]
    time_dim = next(d for d in obs_dims if d["id"] in ("TIME_PERIOD", "TIME"))
    periods = [v.get("value", v.get("id")) for v in time_dim["values"]]
    rows = []
    for series in data["dataSets"][0]["series"].values():
        for idx, vals in series["observations"].items():
            rows.append((parse_period(periods[int(idx)]), pd.to_numeric(vals[0], errors="coerce")))
    return pd.DataFrame(rows, columns=["date", "value"]).dropna().sort_values("date")


def fetch_imf_datamapper(code: str) -> pd.DataFrame:
    url = f"https://www.imf.org/external/datamapper/api/v1/{code}/IND"
    values = get(url).json()["values"][code]["IND"]
    df = pd.DataFrame(
        [(pd.Timestamp(int(y), 1, 1), float(v)) for y, v in values.items() if v is not None],
        columns=["date", "value"],
    )
    return df.sort_values("date")


def fetch_fred_diff(code: str) -> pd.DataFrame:
    """'A-B': series A minus series B, on dates where both are published."""
    a, b = code.split("-")
    m = fetch_fred(a).merge(fetch_fred(b), on="date", suffixes=("_a", "_b"))
    return pd.DataFrame({"date": m["date"], "value": m["value_a"] - m["value_b"]})


FETCHERS = {"fred": fetch_fred, "fred_diff": fetch_fred_diff, "imf_sdmx": fetch_imf_sdmx, "imf_datamapper": fetch_imf_datamapper}


# ---------- Transformations ----------

def transform(s: dict, df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    df["value"] = df["value"] * s.get("scale", 1)
    return df[df["date"] >= SAMPLE_START].reset_index(drop=True)


# ---------- Main ----------

def main() -> int:
    DATA_DIR.mkdir(exist_ok=True)
    run_time = datetime.now(timezone.utc).replace(microsecond=0)
    meta = json.loads(META_PATH.read_text()) if META_PATH.exists() else {}
    meta.setdefault("series", {})
    log_rows, n_ok = [], 0

    print(f"Refresh run started {run_time.isoformat()}")
    for s in SERIES:
        sid = s["id"]
        print(f"  {sid:<16} {s['fetcher']}:{s['code']}")
        try:
            df = transform(s, FETCHERS[s["fetcher"]](s["code"]))
            if df.empty:
                raise RuntimeError("source returned no observations")
            df.to_csv(DATA_DIR / f"{sid}.csv", index=False, date_format="%Y-%m-%d")
            last = df.iloc[-1]
            extra = {}
            if s["kind"] == "line_projection":
                # annual WEO series: report the latest year before the current year (actual/estimate),
                # and the projection horizon separately
                hist = df[pd.to_datetime(df["date"]).dt.year < run_time.year]
                extra = {"projections_through": last_date(last["date"])[:4]}
                last = hist.iloc[-1]
            info = {
                "status": "ok",
                "rows": int(len(df)),
                "first_obs": last_date(df.iloc[0]["date"]),
                "latest_obs": last_date(last["date"]),
                "latest_value": round(float(last["value"]), 3),
                "last_success_utc": run_time.isoformat(),
                **extra,
            }
            meta["series"][sid] = info
            n_ok += 1
            msg = ""
            print(f"    ok: {len(df)} rows, latest {info['latest_obs']} = {info['latest_value']}")
        except Exception as err:  # noqa: BLE001
            prev = meta["series"].get(sid, {})
            info = {**prev, "status": "failed (kept previous data)", "last_error_utc": run_time.isoformat()}
            meta["series"][sid] = info
            msg = str(err)[:300]
            print(f"    FAILED: {msg}")
        log_rows.append({
            "run_utc": run_time.isoformat(),
            "series_id": sid,
            "status": "ok" if info["status"] == "ok" else "failed",
            "rows": info.get("rows"),
            "latest_obs": info.get("latest_obs"),
            "latest_value": info.get("latest_value"),
            "message": msg,
        })

    meta["last_run_utc"] = run_time.isoformat()
    meta["last_run_result"] = f"{n_ok}/{len(SERIES)} series ok"
    if n_ok == len(SERIES):
        meta["last_successful_refresh_utc"] = run_time.isoformat()
    META_PATH.write_text(json.dumps(meta, indent=2))

    log = pd.DataFrame(log_rows)
    if LOG_PATH.exists():
        log = pd.concat([pd.read_csv(LOG_PATH), log], ignore_index=True)
    log.to_csv(LOG_PATH, index=False)

    print(f"Refresh run finished: {meta['last_run_result']}")
    return 0 if n_ok == len(SERIES) else 1


def last_date(d) -> str:
    return pd.Timestamp(d).strftime("%Y-%m-%d")


if __name__ == "__main__":
    sys.exit(main())
