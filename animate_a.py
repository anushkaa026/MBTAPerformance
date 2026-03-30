"""
animate_a.py — Animation A: Actual vs. Scheduled Travel Time
-------------------------------------------------------------
Single responsibility: animate two lines building day-by-day across February.
  • Blue line  = mean actual travel time per day
  • Orange line = mean scheduled travel time per day

The vertical red band marks the blizzard (Feb 23–24).

Run this file directly:  python animate_a.py
It saves:  mbta_Red_animation_a.mp4
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation

# Import our two layers (no data work or modeling happens in this file)
from acquire import get_february_dataframe, get_stop_order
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

    # Pull out the data we need from the model's computed fields
    dates = line.dates                          # list of "2026-02-DD" strings
    actual = [line.daily_avg_travel.get(d, None) for d in dates]
    scheduled = [line.daily_avg_scheduled.get(d, None) for d in dates]
    x_positions = list(range(len(dates)))       # 0, 1, 2, … 27 (frame index)

    # ── 2. Set up the figure ────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(11, 5))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#16213e")

    # Shade the blizzard window (Feb 23 = index 22, Feb 24 = index 23)
    ax.axvspan(21.5, 23.5, color="#ff4444", alpha=0.15, label="Blizzard (Feb 23–24)")

    # Create the two line artists (empty at first — animation fills them in)
    (line_actual,) = ax.plot([], [], color="#4fc3f7", linewidth=2.5,
                             label="Actual travel time")
    (line_sched,) = ax.plot([], [], color="#ffb74d", linewidth=2.5,
                            linestyle="--", label="Scheduled travel time")

    # A vertical "today" cursor that moves with each frame
    cursor = ax.axvline(x=0, color="white", alpha=0.4, linewidth=1)

    # Axis labels and formatting
    ax.set_xlim(-0.5, len(dates) - 0.5)
    y_all = [v for v in actual + scheduled if v is not None]
    ax.set_ylim(min(y_all) * 0.9, max(y_all) * 1.1)
    ax.set_xticks(x_positions[::3])          # tick every 3 days to avoid clutter
    ax.set_xticklabels([d[5:] for d in dates[::3]], color="white", fontsize=8)
    ax.tick_params(colors="white")
    ax.spines[["top", "right"]].set_visible(False)
    for spine in ax.spines.values():
        spine.set_edgecolor("#444")

    ax.set_title("Red Line — February 2026\nActual vs. Scheduled Travel Time",
                 color="white", fontsize=13, pad=12)
    ax.set_xlabel("Date (MM-DD)", color="white")
    ax.set_ylabel("Mean travel time (seconds)", color="white")

    blizzard_patch = mpatches.Patch(color="#ff4444", alpha=0.4, label="Blizzard (Feb 23–24)")
    ax.legend(handles=[line_actual, line_sched, blizzard_patch],
              facecolor="#1a1a2e", labelcolor="white", fontsize=9)

    # ── 3. Animation update function ────────────────────────────────────────
    def update(frame, x_pos, act, sched, line_act, line_sch, cur):
        """
        Called once per frame.  frame goes from 0 to 27.
        We reveal data up to and including index `frame`.
        """
        # Slice data up to the current frame
        x_now = x_pos[:frame + 1]
        act_now = act[:frame + 1]
        sch_now = sched[:frame + 1]

        # Update the line data in place (never create new artists here)
        line_act.set_data(x_now, act_now)
        line_sch.set_data(x_now, sch_now)
        cur.set_xdata([frame])          # move the cursor

        return line_act, line_sch, cur

    # ── 4. Create and save the animation ───────────────────────────────────
    anim = FuncAnimation(
        fig,
        update,
        frames=len(dates),
        fargs=(x_positions, actual, scheduled, line_actual, line_sched, cursor),
        interval=200,       # milliseconds between frames
        blit=True,
    )

    output_file = "mbta_Red_animation_a.mp4"
    print(f"Saving {output_file} …")
    anim.save(output_file, fps=5, dpi=120)
    print("Done! ✓")
    plt.close(fig)


if __name__ == "__main__":
    main()
