"""Polls read by hand on the pollster's own page: data/manual_polls.csv.

Wikipedia's tables can stop being updated for weeks. A poll missing there can be added here, one row per answer
option, with the page it was read on and the day it was checked. The file is the only source of truth for these
rows: every run drops the manual rows in polls.csv and adds the file's again, so an edit or a deletion here takes
effect, and a later Wikipedia copy of the same poll is set aside by dedupe.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import config
from .schema import POLL_COLUMNS, canonical_pollster, make_poll_id, validate_polls

PATH = config.DATA_DIR / "manual_polls.csv"
COLUMNS = ["race_id", "pollster", "sponsor", "start_date", "end_date", "sample_size", "population", "candidate", "pct",
           "source_url", "checked", "notes"]


def load(path: Path | None = None) -> pd.DataFrame:
    """The hand-checked polls in polls.csv's columns. Raises ValueError on a row that could not be published."""
    path = path or PATH
    if not path.exists():
        return pd.DataFrame(columns=POLL_COLUMNS)
    raw = pd.read_csv(path, dtype={"sponsor": str, "population": str, "notes": str}).fillna({"sponsor": "", "population": "", "notes": ""})
    if raw.empty:
        return pd.DataFrame(columns=POLL_COLUMNS)
    for i, r in raw.iterrows():
        race, where = config.RACE_BY_ID.get(r["race_id"]), f"{path.name} line {i + 2}"
        if race is None or r["candidate"] not in race.candidates:
            raise ValueError(f"{where}: unknown race or answer option: {r['race_id']}, {r['candidate']}")
        if not str(r["source_url"]).startswith("https://"):
            raise ValueError(f"{where}: needs an https source_url")
        dates = [pd.to_datetime(r[c], format="%Y-%m-%d", errors="coerce") for c in ("start_date", "end_date", "checked")]
        if any(pd.isna(d) for d in dates) or not dates[0] <= dates[1] <= dates[2]:
            raise ValueError(f"{where}: needs start_date <= end_date <= checked, as YYYY-MM-DD")
    out = raw.assign(source_type="manual", fetched_at=raw["checked"] + "T00:00:00Z")
    out["poll_id"] = [make_poll_id(r, canonical_pollster(p), e, pop) for r, p, e, pop in
                      zip(out["race_id"], out["pollster"], out["end_date"], out["population"])]
    clean = validate_polls(out)
    if len(clean) != len(out):
        raise ValueError(f"{path.name}: a row is a duplicate or has an impossible percentage")
    return clean
