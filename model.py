"""
model.py — Model Layer
-----------------------
Single responsibility: hold the cleaned DataFrame and expose all
aggregated data as easy-to-use computed properties.

No data fetching and no plotting happens here.
The animation files import SubwayLine and use ONLY its fields.
"""

import pandas as pd
from pydantic import BaseModel, computed_field

# Allow Pydantic to store a pandas DataFrame (not a standard Python type)
from pydantic import ConfigDict


class SubwayLine(BaseModel):
    """
    Represents one subway line for one month of service data.

    Pass in the cleaned DataFrame from acquire.py and the stop list.
    All computed fields are automatically calculated from those inputs.
    """

    # ── Required inputs ────────────────────────────────────────────────────────
    route_name: str          # Human-readable label, e.g. "Red Line"
    route_id: str            # LAMP trunk_route_id value, e.g. "Red"
    df: pd.DataFrame         # Cleaned DataFrame from acquire.get_february_dataframe()
    stop_order: list[str]    # Geographic stop order from acquire.get_stop_order()

    # Tell Pydantic it's OK to store a DataFrame (which isn't a built-in type)
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # ── Computed fields ────────────────────────────────────────────────────────
    # These properties are calculated automatically — you never set them by hand.
    # The animation files read these instead of touching self.df directly.

    @computed_field
    @property
    def stops(self) -> list[str]:
        """
        Return the ordered list of station names.
        Only include stops that actually appear in the data.
        """
        present = set(self.df["parent_station"].unique())
        return [s for s in self.stop_order if s in present]

    @computed_field
    @property
    def dates(self) -> list[str]:
        """Return the sorted list of service dates as 'YYYY-MM-DD' strings."""
        unique_dates = sorted(self.df["service_date"].unique())
        return [str(d) for d in unique_dates]

    @computed_field
    @property
    def daily_avg_travel(self) -> dict[str, float]:
        """
        For each service date, compute the mean actual travel time (seconds)
        across all trip-stop pairs on that date.

        Returns a dict like {"2026-02-01": 123.4, "2026-02-02": 130.1, …}
        """
        grouped = self.df.groupby("service_date")["travel_time_seconds"].mean()
        return {str(date): float(val) for date, val in grouped.items()}

    @computed_field
    @property
    def daily_avg_scheduled(self) -> dict[str, float]:
        """
        For each service date, compute the mean *scheduled* travel time (seconds).

        Note: scheduled_travel_time is null for unplanned trips (common on storm days),
        so we drop nulls here.  This means storm-day averages are based on fewer trips.
        """
        clean = self.df.dropna(subset=["scheduled_travel_time"])
        grouped = clean.groupby("service_date")["scheduled_travel_time"].mean()
        return {str(date): float(val) for date, val in grouped.items()}

    @computed_field
    @property
    def travel_by_stop_and_day(self) -> pd.DataFrame:
        """
        Pivot table: rows = stops (in geographic order), columns = dates.
        Each cell = mean actual travel_time_seconds at that stop on that day.

        This is the 2-D array the heatmap animation calls set_array() on.
        Missing combinations are filled with NaN.
        """
        pivot = self.df.pivot_table(
            index="parent_station",
            columns="service_date",
            values="travel_time_seconds",
            aggfunc="mean",
        )

        # Re-index rows so stops appear in geographic order (not alphabetical)
        pivot = pivot.reindex(self.stops)

        # Make sure columns are sorted date order
        pivot = pivot.sort_index(axis=1)

        # Rename columns to strings so they're easy to label on the plot
        pivot.columns = [str(c) for c in pivot.columns]

        return pivot
