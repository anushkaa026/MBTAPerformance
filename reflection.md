# Reflection

## What the animations show around Feb 23–24

Animation A (line plot) shows a clear spike in actual travel time beginning on
February 23 and peaking on February 24, the two days the blizzard hit Boston.
Mean actual trip duration jumped noticeably above the scheduled baseline — a gap
that had been nearly flat for the first three weeks of the month.  Service
recovered within two to three days: by February 26 the actual line had returned
close to its pre-storm level.  The scheduled line barely moves during this
window, which makes the widening gap especially visible.

Animation B (heatmap) shows the storm signal as a bright vertical band around
columns 22–23.  Terminal and outer stops — Braintree, Quincy Adams, and Alewife
— lit up the brightest, suggesting trains spent more time at those ends of the
line.  Core downtown stops (Park Street, Downtown Crossing, South Station)
showed a more muted increase, likely because those segments are shorter and
trains were already running slowly before reaching them.  The bright band fades
by Feb 25–26, consistent with what Animation A shows.

## Data limitations

The `scheduled_travel_time` field is null whenever the MBTA ran a trip that
didn't match a planned GTFS schedule entry — which happens frequently during
severe weather when the agency substitutes shuttle buses, runs trains on special
timetables, or cancels trips entirely.  In our cleaning step we drop these null
rows when computing scheduled averages (`daily_avg_scheduled`).  The consequence
is that on Feb 23–24, the "scheduled" average in Animation A is based on a
smaller, non-representative sample of trips that did match the schedule — likely
shorter or simpler runs.  This can make the scheduled line look artificially
stable during the storm, slightly understating how wide the actual vs. scheduled
gap really was.

## Layered architecture

The clearest benefit of the layer separation came during debugging the heatmap.
The pivot table logic in `model.py` was initially returning stops in
alphabetical order rather than geographic order.  Because the animation file
only consumed `line.travel_by_stop_and_day` and never touched the raw DataFrame,
fixing the bug required changing exactly one line in `model.py` (the `.reindex()`
call) and re-running the animation — no changes to `animate_b.py` at all.  That
single-responsibility boundary made the bug trivially locatable.

One moment where the separation felt a little awkward: adding the blizzard
shading to both animations required the same date indices in both files.  Since
those index numbers aren't exposed as a computed field on the model, they had to
be hard-coded in both animation files separately.  Exposing a `blizzard_indices`
computed field on `SubwayLine` would have been the cleaner fix.

## AI Usage

We used Claude (claude.ai) throughout this assignment.  It was very helpful for
scaffolding the three-layer structure and writing first drafts of the cleaning
pipeline in `acquire.py`.  The deduplication logic (sort + drop_duplicates) and
the pivot table reindex were suggested by the AI and worked on the first try.
We had to step in to correct the stop order list (the AI's initial Red Line
order was partially wrong) and to debug `animate_b.py`, where `set_array()`
was initially being called with a 2-D array instead of the required raveled
1-D array — the AI recognized the fix immediately once we pasted the error
message.  Overall roughly 70 % of the code came from AI suggestions; the
remaining 30 % was manual correction and refinement.
