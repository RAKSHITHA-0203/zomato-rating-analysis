"""Reusable EDA summaries and data-backed business insights."""

from typing import Dict, List, Optional

import numpy as np
import pandas as pd


MIN_VOTES_FOR_TOP_RATED = 100
MIN_RESTAURANTS_FOR_LOCATION = 10
MIN_RESTAURANTS_FOR_CUISINE = 10


def _location_column(data: pd.DataFrame) -> Optional[str]:
    if "location" in data.columns:
        return "location"
    if "listed_in_city" in data.columns:
        return "listed_in_city"
    return None


def _overview(data: pd.DataFrame, cleaning_report: Dict[str, object]) -> Dict[str, object]:
    name_count = int(data["name"].nunique()) if "name" in data.columns else None
    location_column = _location_column(data)
    location_count = (
        int(data[location_column].nunique(dropna=True))
        if location_column is not None
        else None
    )
    return {
        "restaurant_records": int(len(data)),
        "unique_restaurant_names": name_count,
        "unique_locations": location_count,
        "duplicate_records_before_removal": cleaning_report.get(
            "duplicate_rows_removed"
        ),
        "missing_values_by_column": {
            column: int(count)
            for column, count in data.isna().sum().items()
        },
        "data_types": {column: str(dtype) for column, dtype in data.dtypes.items()},
    }


def _rating_summary(data: pd.DataFrame, rating_scale: Optional[float]) -> Dict[str, object]:
    ratings = data["rating"].dropna()
    return {
        "valid_rating_count": int(ratings.size),
        "rating_scale": rating_scale,
        "mean": float(ratings.mean()) if not ratings.empty else None,
        "median": float(ratings.median()) if not ratings.empty else None,
        "minimum": float(ratings.min()) if not ratings.empty else None,
        "maximum": float(ratings.max()) if not ratings.empty else None,
    }


def _cuisine_tables(data: pd.DataFrame) -> tuple:
    if "cuisines" not in data.columns:
        return pd.DataFrame(), pd.DataFrame()
    columns = ["cuisine", "restaurant_records", "average_rating", "total_votes"]
    expanded = data.loc[data["cuisines"].notna()].copy()
    if expanded.empty:
        return pd.DataFrame(columns=columns), pd.DataFrame(columns=columns)
    expanded["_record_id"] = expanded.index
    expanded["cuisine"] = expanded["cuisines"].str.split(",")
    expanded = expanded.explode("cuisine")
    expanded["cuisine"] = expanded["cuisine"].astype("string").str.strip()
    expanded = expanded.loc[expanded["cuisine"].notna() & expanded["cuisine"].ne("")]
    expanded = expanded.drop_duplicates(subset=["cuisine", "_record_id"])

    aggregations = {
        "restaurant_records": ("cuisine", "size"),
        "rated_records": ("rating", "count"),
        "average_rating": ("rating", "mean"),
    }
    if "votes" in expanded.columns:
        aggregations["total_votes"] = ("votes", lambda values: values.sum(min_count=1))
    else:
        aggregations["total_votes"] = ("cuisine", lambda values: np.nan)

    cuisine_stats = (
        expanded.groupby("cuisine", as_index=False)
        .agg(**aggregations)
        .sort_values(["restaurant_records", "cuisine"], ascending=[False, True])
        .reset_index(drop=True)
    )
    common = cuisine_stats.head(10).copy()
    rated = cuisine_stats.loc[
        cuisine_stats["rated_records"] >= MIN_RESTAURANTS_FOR_CUISINE
    ].sort_values(["average_rating", "restaurant_records"], ascending=[False, False])
    return common, rated.reset_index(drop=True)


def _cost_categories(data: pd.DataFrame) -> pd.DataFrame:
    enriched = data.copy()
    enriched["cost_category"] = pd.Series(pd.NA, index=enriched.index, dtype="string")
    if "cost_for_two" not in enriched.columns:
        return enriched
    costs = enriched["cost_for_two"].dropna()
    if costs.nunique() < 2:
        return enriched
    bins = pd.qcut(costs, q=min(4, int(costs.nunique())), duplicates="drop")
    codes = bins.cat.codes
    labels = {
        code: "Cost quartile {0}".format(code + 1)
        for code in sorted(set(codes.tolist()))
        if code >= 0
    }
    enriched.loc[costs.index, "cost_category"] = codes.map(labels).astype("string")
    return enriched


def _group_comparison(data: pd.DataFrame, column: str) -> pd.DataFrame:
    available = data.loc[data[column].isin(["Yes", "No"])]
    if available.empty:
        return pd.DataFrame(
            columns=[
                "availability",
                "restaurant_records",
                "rated_records",
                "average_rating",
                "mean_votes",
                "total_votes",
            ]
        )
    aggregations = {
        "restaurant_records": ("rating", "size"),
        "rated_records": ("rating", "count"),
        "average_rating": ("rating", "mean"),
    }
    if "votes" in available.columns:
        aggregations["mean_votes"] = ("votes", "mean")
        aggregations["total_votes"] = ("votes", lambda values: values.sum(min_count=1))
    return (
        available.groupby(column, as_index=False)
        .agg(**aggregations)
        .rename(columns={column: "availability"})
    )


def _business_insights(
    data: pd.DataFrame,
    locations: pd.DataFrame,
    cuisines: pd.DataFrame,
    cost_summary: pd.DataFrame,
    engagement: Dict[str, object],
    comparisons: Dict[str, pd.DataFrame],
) -> List[str]:
    insights = []
    if not locations.empty:
        best = locations.iloc[0]
        insights.append(
            "Among locations with at least {0} valid ratings, {1} has the "
            "highest mean rating ({2:.2f}; n={3} rated records).".format(
                MIN_RESTAURANTS_FOR_LOCATION,
                best["location"],
                best["average_rating"],
                int(best["rated_records"]),
            )
        )
    if not cuisines.empty:
        best = cuisines.iloc[0]
        insights.append(
            "Among cuisines with at least {0} valid ratings, {1} has the "
            "highest mean rating ({2:.2f}; n={3} rated records).".format(
                MIN_RESTAURANTS_FOR_CUISINE,
                best["cuisine"],
                best["average_rating"],
                int(best["rated_records"]),
            )
        )
    if "cost_for_two" in data.columns and data["cost_for_two"].notna().any():
        cost_mean = data["cost_for_two"].mean()
        insights.append(
            "The mean listed cost for two is {0:.2f} across {1} records with "
            "a parseable cost.".format(cost_mean, int(data["cost_for_two"].notna().sum()))
        )
    rated_cost = cost_summary.dropna(subset=["average_rating"])
    if len(rated_cost) >= 2:
        lowest = rated_cost.sort_values("median_cost_for_two").iloc[0]
        highest = rated_cost.sort_values("median_cost_for_two").iloc[-1]
        direction = (
            "higher"
            if highest["average_rating"] > lowest["average_rating"]
            else "not higher"
        )
        insights.append(
            "The highest-cost group has a {0} mean rating than the lowest-cost "
            "group ({1:.2f} vs {2:.2f}); these are observational comparisons "
            "and do not show that price causes ratings.".format(
                direction,
                highest["average_rating"],
                lowest["average_rating"],
            )
        )
    if engagement.get("correlation") is not None:
        insights.append(
            "Votes and ratings have a Pearson correlation of {0:.3f} across "
            "{1} complete records. This association is not evidence of causation."
            .format(engagement["correlation"], engagement["paired_records"])
        )
    for column, label in (("online_order", "online ordering"), ("book_table", "table booking")):
        comparison = comparisons.get(column, pd.DataFrame())
        if {"Yes", "No"}.issubset(set(comparison.get("availability", []))):
            means = comparison.set_index("availability")["average_rating"]
            if means.notna().all():
                insights.append(
                    "Records marked as offering {0} average {1:.2f} compared with "
                    "{2:.2f} for records marked No; group sizes are {3} and {4}."
                    .format(
                        label,
                        means["Yes"],
                        means["No"],
                        int(comparison.set_index("availability").loc["Yes", "restaurant_records"]),
                        int(comparison.set_index("availability").loc["No", "restaurant_records"]),
                    )
                )
    return insights


def analyze_restaurants(
    data: pd.DataFrame,
    cleaning_report: Dict[str, object],
) -> Dict[str, object]:
    """Calculate EDA tables, using sample thresholds for fairer comparisons."""
    if "rating" not in data.columns:
        raise ValueError(
            "No rating column was found after column normalization. "
            "Available columns: {0}".format(", ".join(data.columns))
        )

    rating_scale = cleaning_report.get("rating_scale")
    enriched = _cost_categories(data)
    rating_summary = _rating_summary(enriched, rating_scale)
    rating_categories = (
        enriched["rating_category"].value_counts(sort=False, dropna=True).rename_axis("rating_category")
        .reset_index(name="restaurant_records")
    ) if "rating_category" in enriched else pd.DataFrame()

    votes_available = "votes" in enriched.columns
    if votes_available:
        top_rated = enriched.loc[
            enriched["rating"].notna()
            & enriched["votes"].ge(MIN_VOTES_FOR_TOP_RATED)
        ].sort_values(["rating", "votes"], ascending=[False, False]).head(10)
        top_votes = (
            enriched.loc[enriched["votes"].notna()]
            .sort_values("votes", ascending=False)
            .head(10)
        )
    else:
        top_rated = enriched.iloc[0:0].copy()
        top_votes = enriched.iloc[0:0].copy()

    location_column = _location_column(enriched)
    if location_column is not None:
        location_aggregations = {
            "restaurant_records": ("rating", "size"),
            "rated_records": ("rating", "count"),
            "average_rating": ("rating", "mean"),
        }
        if votes_available:
            location_aggregations["total_votes"] = (
                "votes",
                lambda values: values.sum(min_count=1),
            )
        locations = (
            enriched.loc[enriched[location_column].notna()]
            .groupby(location_column, as_index=False)
            .agg(**location_aggregations)
            .rename(columns={location_column: "location"})
        )
        locations = locations.loc[
            locations["rated_records"] >= MIN_RESTAURANTS_FOR_LOCATION
        ].sort_values(["average_rating", "restaurant_records"], ascending=[False, False])
        locations = locations.reset_index(drop=True)
    else:
        locations = pd.DataFrame()

    common_cuisines, rated_cuisines = _cuisine_tables(enriched)
    if "cost_for_two" in enriched.columns:
        cost_summary = (
            enriched.loc[enriched["cost_category"].notna()]
            .groupby("cost_category", as_index=False)
            .agg(
                restaurant_records=("cost_category", "size"),
                median_cost_for_two=("cost_for_two", "median"),
                average_rating=("rating", "mean"),
            )
        )
    else:
        cost_summary = pd.DataFrame()

    engagement = {"paired_records": 0, "correlation": None}
    if votes_available:
        paired = enriched[["votes", "rating"]].dropna()
        engagement["paired_records"] = int(len(paired))
        if len(paired) >= 2 and paired["votes"].nunique() > 1 and paired["rating"].nunique() > 1:
            engagement["correlation"] = float(paired["votes"].corr(paired["rating"]))

    comparisons = {}
    for column in ("online_order", "book_table"):
        if column in enriched.columns:
            comparisons[column] = _group_comparison(enriched, column)

    insights = _business_insights(
        enriched,
        locations,
        rated_cuisines,
        cost_summary,
        engagement,
        comparisons,
    )
    return {
        "data": enriched,
        "overview": _overview(enriched, cleaning_report),
        "rating_summary": rating_summary,
        "rating_categories": rating_categories,
        "top_rated": top_rated,
        "top_votes": top_votes,
        "locations": locations,
        "common_cuisines": common_cuisines,
        "rated_cuisines": rated_cuisines,
        "cost_summary": cost_summary,
        "engagement": engagement,
        "comparisons": comparisons,
        "business_insights": insights,
    }
