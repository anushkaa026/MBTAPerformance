"""
model.py
Model Layer — single responsibility: represent the subway line and its
computed properties as a Pydantic model.
No data fetching, no plotting.
"""

import pandas as pd
from pydantic import BaseModel, computed_field, ConfigDict


class SubwayLine(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    route_name: str          # e.g. "Red Line"
    route_id: str            # e.g. "Red"
    df: pd.DataFrame         # cleaned DataFrame from acquire.py
    stop_order: list[str]    # ordered station names from acquire.get_stop_order()

    # ── Basic computed fields ─────────────────────────────────────────────

    @computed_field
    @property
    def stops(self) -> list[str]:
        """Ordered list of station names present in the data."""
        present = set(self.df["parent_station"].unique())
        return [s for s in self.stop_order if s in present]

    @computed_field
    @property
    def dates(self) -> list[str]:
        """Sorted list of service dates in February as 'YYYY-MM-DD' strings."""
        return sorted(self.df["service_date"].astype(str).unique().tolist())

    # ── Daily aggregates ──────────────────────────────────────────────────

    @computed_field
    @property
    def daily_avg_travel(self) -> dict[str, float]:
        """Date string → mean actual travel time (seconds) across all trip-stop rows."""
        result = (
            self.df
            .groupby("service_date")["travel_time_seconds"]
            .mean()
        )
        return {str(k): float(v) for k, v in result.items()}

    @computed_field
    @property
    def daily_avg_scheduled(self) -> dict[str, float]:
        """
        Date string → mean scheduled travel time (seconds).
        Drops nulls — storm days will have fewer matching trips.
        """
        result = (
            self.df
            .dropna(subset=["scheduled_travel_time"])
            .groupby("service_date")["scheduled_travel_time"]
            .mean()
        )
        return {str(k): float(v) for k, v in result.items()}

    # ── Heatmap table ─────────────────────────────────────────────────────

    @computed_field
    @property
    def travel_by_stop_and_day(self) -> pd.DataFrame:
        """
        Pivot table: rows = stops (geographic order), columns = dates,
        values = mean travel_time_seconds at that stop on that day.
        Missing cells are filled with the day mean so the heatmap has no gaps.
        """
        stop_df = self.df.copy()
        stop_df["service_date"] = stop_df["service_date"].astype(str)

        pivot = stop_df.pivot_table(
            index="parent_station",
            columns="service_date",
            values="travel_time_seconds",
            aggfunc="mean",
        )

        # Reindex to geographic order
        pivot = pivot.reindex(self.stops)

        # Fill NaN cells with the day's mean
        pivot = pivot.apply(lambda col: col.fillna(col.mean()), axis=0)

        return pivot

    @computed_field
    @property
    def heatmap_vmin(self) -> float:
        """Global minimum travel time across all stops and days."""
        return float(self.travel_by_stop_and_day.min().min())

    @computed_field
    @property
    def heatmap_vmax(self) -> float:
        """Global maximum travel time across all stops and days."""
        return float(self.travel_by_stop_and_day.max().max())
