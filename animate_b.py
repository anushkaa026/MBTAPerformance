"""
animate_b.py
Animation Layer B — single responsibility: consume SubwayLine computed fields
and produce an animated stop × day travel time heatmap.
No data fetching, no aggregation.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from acquire import get_february_dataframe, get_stop_order, RED_LINE_STOP_LABELS
from model import SubwayLine


def build_model() -> SubwayLine:
    df = get_february_dataframe("Red")
    return SubwayLine(
        route_name="Red Line",
        route_id="Red",
        df=df,
        stop_order=get_stop_order("Red"),
    )


def main():
    line = build_model()

    pivot    = line.travel_by_stop_and_day   # rows=stop IDs, cols=date strings
    stops    = list(pivot.index)             # GTFS IDs in geographic order
    dates    = list(pivot.columns)           # 'YYYY-MM-DD' strings
    n_stops  = len(stops)
    n_days   = len(dates)

    # Human-readable y-axis labels
    stop_display = [RED_LINE_STOP_LABELS.get(s, s) for s in stops]

    # Full data array — revealed column by column
    full_data = pivot.values.astype(float)   # shape (n_stops, n_days)

    # Initialize display array with NaN (blank until revealed)
    display = np.full_like(full_data, np.nan)

    # Global color scale — set once so colormap stays consistent across frames
    vmin = float(np.nanmin(full_data))
    vmax = float(np.nanmax(full_data))

    def short_date(d: str) -> str:
        from datetime import datetime
        dt = datetime.strptime(d, "%Y-%m-%d")
        return dt.strftime("%b %-d")

    # ── Figure setup ──────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(13, 7))
    fig.patch.set_facecolor("#0f1117")
    ax.set_facecolor("#0f1117")

    im = ax.imshow(
        display,
        aspect="auto",
        cmap="plasma",
        vmin=vmin,
        vmax=vmax,
        origin="upper",
        interpolation="nearest",
    )

    # Colorbar
    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Mean Travel Time (seconds)", color="white", fontsize=10)
    cbar.ax.yaxis.set_tick_params(color="white")
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color="white")

    # y-axis: human-readable station names
    ax.set_yticks(range(n_stops))
    ax.set_yticklabels(stop_display, fontsize=8, color="white")

    # x-axis: date labels every 7 days
    tick_positions = list(range(0, n_days, 7))
    ax.set_xticks(tick_positions)
    ax.set_xticklabels([short_date(dates[i]) for i in tick_positions],
                       fontsize=9, color="white")

    ax.set_title("Red Line — Stop × Day Travel Time Heatmap, February 2026",
                 color="white", fontsize=13, pad=12)
    ax.set_xlabel("Date", color="#aaa", fontsize=10)
    ax.set_ylabel("Station (Braintree → Alewife / Ashmont)", color="#aaa", fontsize=10)
    for spine in ax.spines.values():
        spine.set_edgecolor("#444")

    # Blizzard marker
    blizzard_col = dates.index("2026-02-23") if "2026-02-23" in dates else None
    if blizzard_col is not None:
        ax.axvline(blizzard_col - 0.5, color="#ff4444", linewidth=1.5,
                   linestyle="--", alpha=0.8)
        ax.text(blizzard_col - 0.4, -1.2, "Blizzard →",
                color="#ff4444", fontsize=8, va="top")

    date_text = ax.text(0.02, 1.02, "", transform=ax.transAxes,
                        color="white", fontsize=10, va="bottom")

    # ── Update function ───────────────────────────────────────────────────────
    def update(frame, display, full_data, im, date_text, dates):
        display[:, frame] = full_data[:, frame]
        im.set_array(display)
        date_text.set_text(f"Revealing: {short_date(dates[frame])}")
        return im, date_text

    # ── Build and save animation ──────────────────────────────────────────────
    anim = FuncAnimation(
        fig,
        update,
        frames=n_days,
        fargs=(display, full_data, im, date_text, dates),
        interval=300,
        blit=True,
    )

    out = "mbta_red_animation_b.mp4"
    anim.save(out, fps=5, dpi=150, writer="ffmpeg")
    print(f"Saved → {out}")
    plt.show()


if __name__ == "__main__":
    main()
