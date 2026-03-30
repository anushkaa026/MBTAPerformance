# MBTA February 2026 — Blizzard Animation

**Subway line chosen:** Red Line

---

## File layout

| File | What it does |
|---|---|
| `acquire.py` | Downloads / caches 28 days of LAMP data, cleans it |
| `model.py` | `SubwayLine` Pydantic model with computed fields |
| `animate_a.py` | Animation A — actual vs. scheduled travel time (line plot) |
| `animate_b.py` | Animation B — stop × day travel time heatmap |
| `reflection.md` | Written reflection |
| `README.md` | This file |

---

## Setup

Install dependencies (once):

```bash
conda install pandas pyarrow pydantic matplotlib ffmpeg -y
# or with pip:
pip install pandas pyarrow pydantic matplotlib
```

---

## How to run

**Step 1 — pre-fetch the data** (takes ~1 minute the first time; cached after that):

```bash
python acquire.py
```

This saves `february_2026_red.parquet` in your working directory.

**Step 2 — run Animation A** (actual vs. scheduled line plot):

```bash
python animate_a.py
# saves: mbta_Red_animation_a.mp4
```

**Step 3 — run Animation B** (stop × day heatmap):

```bash
python animate_b.py
# saves: mbta_Red_animation_b.mp4
```

---

## Notes

- The data is fetched from `https://performancedata.mbta.com/` using the URL pattern in `acquire.py`.
- If a particular day's file is unavailable, `acquire.py` skips it and prints a warning.
- The blizzard on February 23–24 appears as a visible spike in Animation A and a bright vertical band in Animation B.
- `scheduled_travel_time` is null for unscheduled/storm-day trips; see `reflection.md` for details on how this affects Animation A.
