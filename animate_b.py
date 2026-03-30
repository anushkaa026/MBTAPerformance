"""
animate_b.py — Animation B: Stop × Day Travel Time Heatmap
-----------------------------------------------------------
Single responsibility: animate a heatmap that reveals one column (day) per frame.
  • Rows   = stations in geographic order (south → north)
  • Columns = days of February
  • Color   = mean actual travel time (seconds); brighter = slower

Run this file directly:  python animate_b.py
It saves:  mbta_Red_animation_b.mp4
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.animation import FuncAnimation

from acquire import get_february_dataframe, get_stop_order, RED_LINE_STOP_LABELS
from model import SubwayLine


def main():
    # ── 1. Build the model ──────────────────────────────────────────────────
    print("Loading data …")
    df = get_february_dataframe("Red")
    stops = get_stop_order("Red")

    line = SubwayLine(
        route_name="Red Line",
        route_id="Red",
        df=df,
        stop_order=stops,
    )

    # The pivot table: shape = (num_stops, 28)
    pivot = line.travel_by_stop_and_day   # computed field from model.py
    dates = line.dates                    # list of date strings
    stop_labels = line.stops              # ordered stop names

    # ── 2. Prepare the data array ───────────────────────────────────────────
    # Convert to a NumPy array for easy slicing
    full_data = pivot.values.astype(float)           # shape (stops, days)
    num_stops, num_days = full_data.shape

    # Set vmin/vmax from the FULL dataset BEFORE the animation starts.
    # Without this the colormap rescales every frame and the storm signal is lost.
    vmin = float(np.nanmin(full_data))
    vmax = float(np.nanmax(full_data))

    # Start with a blank canvas (all NaN → shows as gray)
    display_data = np.full_like(full_data, np.nan)

    # ── 3. Set up the figure ────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(13, 7))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#16213e")

    # imshow renders the 2-D array as a colored grid.
    # We set the fixed color scale here so it never changes during the animation.
    im = ax.imshow(
        display_data,
        aspect="auto",
        cmap="plasma",          # perceptually uniform; bright = high travel time
        vmin=vmin,
        vmax=vmax,
        origin="upper",         # first row at the top
        interpolation="nearest",
    )

    # Color bar
    cbar = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
    cbar.set_label("Mean travel time (seconds)", color="white")
    cbar.ax.yaxis.set_tick_params(color="white")
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color="white")

    # Y-axis: human-readable station names
    readable_labels = [RED_LINE_STOP_LABELS.get(s, s) for s in stop_labels]
    ax.set_yticks(range(num_stops))
    ax.set_yticklabels(readable_labels, color="white", fontsize=8)

    # X-axis: day labels (we update these dynamically, but pre-set the range)
    ax.set_xlim(-0.5, num_days - 0.5)
    ax.set_xticks(range(num_days))
    ax.set_xticklabels(
        [d[5:] for d in dates],   # strip "2026-" → show "02-01" etc.
        rotation=45, ha="right", color="white", fontsize=7,
    )
    ax.tick_params(axis="y", colors="white")

    # Blizzard marker: vertical line between Feb 22 and Feb 23 (index 21.5)
    ax.axvline(x=21.5, color="#ff4444", linewidth=2, linestyle="--", alpha=0.8,
               label="Blizzard start (Feb 23)")
    ax.legend(facecolor="#1a1a2e", labelcolor="white", fontsize=9, loc="upper left")

    title = ax.set_title("Red Line — February 2026\nTravel Time by Stop and Day",
                         color="white", fontsize=13, pad=12)

    ax.set_xlabel("Date (MM-DD)", color="white")
    ax.set_ylabel("Station (south → north)", color="white")
    ax.spines[["top", "right", "left", "bottom"]].set_edgecolor("#444")

    fig.tight_layout()

    # ── 4. Animation update function ────────────────────────────────────────
    def update(frame, im, display, full):
        """
        Reveal column `frame` (i.e. day `frame`) of the heatmap.
        We update im.set_array() in place — never create a new imshow.
        """
        # Copy actual data into the display array for the current column
        display[:, frame] = full[:, frame]

        # Flatten to 1-D because set_array expects a 1-D or raveled array
        im.set_array(display.ravel())
        return (im,)

    # ── 5. Create and save the animation ───────────────────────────────────
    anim = FuncAnimation(
        fig,
        update,
        frames=num_days,
        fargs=(im, display_data, full_data),
        interval=250,
        blit=False,
    )

    output_file = "mbta_Red_animation_b.mp4"
    print(f"Saving {output_file} …")
    anim.save(output_file, fps=4, dpi=120)
    print("Done! ✓")
    plt.close(fig)


if __name__ == "__main__":
    main()