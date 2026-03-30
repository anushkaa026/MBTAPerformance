"""
acquire.py — Data Acquisition Layer
------------------------------------
Single responsibility: download raw LAMP data for February 2026,
clean it, and return an analysis-ready DataFrame.

No plotting or modeling happens here.
"""

import os
import pandas as pd

# ── Constants ──────────────────────────────────────────────────────────────────

# The base URL pattern for LAMP Parquet files.
# We swap in the date (e.g. "2026-02-01") to build the full URL.
BASE_URL = (
    "https://performancedata.mbta.com/lamp/subway-on-time-performance-v1"
    "/{date}-subway-on-time-performance-v1.parquet"
)

# Local cache file — we save here after the first download so we never
# have to re-download 28 files during development.
CACHE_FILE = "february_2026_red.parquet"

# We focus on the Red Line.
ROUTE_ID = "Red"

# Red Line stops in geographic order using MBTA place codes.
# These match the "parent_station" column in the LAMP data exactly.
RED_LINE_STOPS = [
    "place-brntn",   # Braintree
    "place-qamnl",   # Quincy Adams
    "place-qnctr",   # Quincy Center
    "place-wlsta",   # Wollaston
    "place-nqncy",   # North Quincy
    "place-jfk",     # JFK/UMass
    "place-andrw",   # Andrew
    "place-brdwy",   # Broadway
    "place-sstat",   # South Station
    "place-dwnxg",   # Downtown Crossing
    "place-pktrm",   # Park Street
    "place-chmnl",   # Charles/MGH
    "place-knncl",   # Kendall/MIT
    "place-cntsq",   # Central
    "place-harsq",   # Harvard
    "place-portr",   # Porter
    "place-davis",   # Davis
    "place-alfcl",   # Alewife
    "place-smmnl",   # Savin Hill
    "place-fldcr",   # Fields Corner
    "place-shmnl",   # Shawmut
    "place-asmnl",   # Ashmont
]

# Human-readable labels for the same stops (used for axis labels in plots)
RED_LINE_STOP_LABELS = {
    "place-brntn": "Braintree",
    "place-qamnl": "Quincy Adams",
    "place-qnctr": "Quincy Center",
    "place-wlsta": "Wollaston",
    "place-nqncy": "North Quincy",
    "place-jfk":   "JFK/UMass",
    "place-andrw": "Andrew",
    "place-brdwy": "Broadway",
    "place-sstat": "South Station",
    "place-dwnxg": "Downtown Crossing",
    "place-pktrm": "Park Street",
    "place-chmnl": "Charles/MGH",
    "place-knncl": "Kendall/MIT",
    "place-cntsq": "Central",
    "place-harsq": "Harvard",
    "place-portr": "Porter",
    "place-davis": "Davis",
    "place-alfcl": "Alewife",
    "place-smmnl": "Savin Hill",
    "place-fldcr": "Fields Corner",
    "place-shmnl": "Shawmut",
    "place-asmnl": "Ashmont",
}


# ── Main public functions ──────────────────────────────────────────────────────

def get_february_dataframe(route_id: str = ROUTE_ID) -> pd.DataFrame:
    """
    Return a cleaned DataFrame of all February 2026 trips for *route_id*.

    On the first call this downloads 28 Parquet files (~30–60 s).
    After that it loads instantly from the local cache file.
    """
    # ── Step 1: load from cache if it already exists ──
    if os.path.exists(CACHE_FILE):
        print(f"Loading cached data from {CACHE_FILE} …")
        return pd.read_parquet(CACHE_FILE)

    # ── Step 2: download all 28 days ──
    print("Downloading February 2026 data (this takes ~1 minute) …")
    frames = []
    for day in range(1, 29):          # days 1 through 28
        date_str = f"2026-02-{day:02d}"   # e.g. "2026-02-01"
        url = BASE_URL.format(date=date_str)
        try:
            df_day = pd.read_parquet(url)
            # Filter to our line immediately — the full file is large
            df_day = df_day[df_day["trunk_route_id"] == route_id]
            frames.append(df_day)
            print(f"  ✓ {date_str}  ({len(df_day):,} rows after filter)")
        except Exception as e:
            print(f"  ✗ {date_str}  could not fetch: {e}")

    df = pd.concat(frames, ignore_index=True)

    # ── Step 3: clean the data ──
    df = _clean(df)

    # ── Step 4: save to cache ──
    df.to_parquet(CACHE_FILE)
    print(f"Saved cleaned data to {CACHE_FILE}")
    return df


def get_stop_order(route_id: str = ROUTE_ID) -> list[str]:
    """
    Return the ordered list of station names for *route_id*.
    The heatmap uses this order for its y-axis.
    """
    if route_id == "Red":
        return RED_LINE_STOPS
    raise ValueError(f"Stop order not defined for route '{route_id}'.")


# ── Cleaning helpers (private) ─────────────────────────────────────────────────

def _clean(df: pd.DataFrame) -> pd.DataFrame:
    """Apply all cleaning steps and return a tidy DataFrame."""

    # 1. Convert service_date to a real date type so we can sort it
    df["service_date"] = pd.to_datetime(df["service_date"], format="%Y%m%d").dt.date

    # 2. Deduplication — each trip_id/stop_id pair may appear many times
    #    (GTFS-RT sends repeated updates). Keep the earliest record only.
    df = df.sort_values("stop_timestamp")
    df = df.drop_duplicates(subset=["trip_id", "stop_id"], keep="first")

    # 3. Drop rows that are missing the columns we actually need
    needed = [
        "trip_id", "service_date", "parent_station",
        "travel_time_seconds", "scheduled_travel_time",
    ]
    df = df.dropna(subset=needed)

    # 4. Only keep stops that belong to our stop order list
    #    (removes auxiliary or test stops)
    df = df[df["parent_station"].isin(RED_LINE_STOPS)]

    # 5. Compute per-trip total travel time by summing segment times
    #    across all stops in a trip.  This turns segment-level rows into
    #    one row per trip with the full end-to-end duration.
    trip_totals = (
        df.groupby(["trip_id", "service_date", "parent_station"], as_index=False)
        .agg(
            travel_time_seconds=("travel_time_seconds", "sum"),
            scheduled_travel_time=("scheduled_travel_time", "sum"),
        )
    )

    print(f"Clean data: {len(trip_totals):,} trip-stop rows across "
          f"{trip_totals['service_date'].nunique()} days.")
    return trip_totals