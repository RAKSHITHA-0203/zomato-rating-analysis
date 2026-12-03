"""Chart generation for cleaned restaurant data."""

from pathlib import Path
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def _save_figure(figure: plt.Figure, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(output_path, dpi=220, bbox_inches="tight")
    plt.close(figure)
    return output_path


def _rating_histogram(data: pd.DataFrame, output_dir: Path) -> Path:
    ratings = data["rating"].dropna()
    figure, axis = plt.subplots(figsize=(9, 5))
    sns.histplot(ratings, bins=20, kde=False, ax=axis, color="#e4572e")
    axis.set(title="Distribution of Restaurant Ratings", xlabel="Rating", ylabel="Restaurant records")
    return _save_figure(figure, output_dir / "rating_distribution.png")


def _category_chart(data: pd.DataFrame, output_dir: Path) -> Path:
    counts = data["rating_category"].value_counts(sort=False, dropna=True)
    figure, axis = plt.subplots(figsize=(10, 5))
    sns.barplot(x=counts.index.astype(str), y=counts.values, color="#4c78a8", ax=axis)
    axis.tick_params(axis="x", rotation=20)
    axis.set(title="Restaurant Records by Rating Category", xlabel="Rating category", ylabel="Restaurant records")
    return _save_figure(figure, output_dir / "rating_categories.png")


def _top_rated_chart(top_rated: pd.DataFrame, output_dir: Path) -> Path:
    if "name" in top_rated.columns:
        labels = top_rated["name"].astype(str)
    else:
        labels = pd.Series(
            ["Restaurant record {0}".format(index + 1) for index in range(len(top_rated))],
            index=top_rated.index,
        )
    if "location" in top_rated.columns:
        labels = labels + " — " + top_rated["location"].fillna("unknown").astype(str)
    chart_data = top_rated.assign(chart_label=labels).sort_values("rating")
    figure, axis = plt.subplots(figsize=(10, 6))
    sns.barplot(data=chart_data, x="rating", y="chart_label", color="#59a14f", ax=axis)
    axis.set(title="Top-Rated Restaurant Records (minimum vote threshold applied)", xlabel="Rating", ylabel="Restaurant record")
    return _save_figure(figure, output_dir / "top_rated_restaurants.png")


def _location_chart(locations: pd.DataFrame, output_dir: Path) -> Path:
    chart_data = locations.head(15).sort_values("average_rating")
    figure, axis = plt.subplots(figsize=(10, 7))
    sns.barplot(data=chart_data, x="average_rating", y="location", color="#f28e2b", ax=axis)
    axis.set(title="Average Ratings by Location (minimum sample threshold applied)", xlabel="Average rating", ylabel="Location")
    return _save_figure(figure, output_dir / "average_rating_by_location.png")


def _popular_cuisine_chart(cuisines: pd.DataFrame, output_dir: Path) -> Path:
    chart_data = cuisines.head(15).sort_values("restaurant_records")
    figure, axis = plt.subplots(figsize=(10, 7))
    sns.barplot(data=chart_data, x="restaurant_records", y="cuisine", color="#76b7b2", ax=axis)
    axis.set(title="Most Common Cuisines", xlabel="Restaurant records", ylabel="Cuisine")
    return _save_figure(figure, output_dir / "most_common_cuisines.png")


def _rated_cuisine_chart(cuisines: pd.DataFrame, output_dir: Path) -> Path:
    chart_data = cuisines.head(15).sort_values("average_rating")
    figure, axis = plt.subplots(figsize=(10, 7))
    sns.barplot(data=chart_data, x="average_rating", y="cuisine", color="#edc948", ax=axis)
    axis.set(title="Average Rating by Cuisine (minimum sample threshold applied)", xlabel="Average rating", ylabel="Cuisine")
    return _save_figure(figure, output_dir / "average_rating_by_cuisine.png")


def _cost_distribution(data: pd.DataFrame, output_dir: Path) -> Path:
    costs = data["cost_for_two"].dropna()
    figure, axis = plt.subplots(figsize=(9, 5))
    sns.histplot(costs, bins=30, kde=False, ax=axis, color="#b07aa1")
    axis.set(title="Distribution of Listed Cost for Two", xlabel="Cost for two (source currency)", ylabel="Restaurant records")
    return _save_figure(figure, output_dir / "cost_distribution.png")


def _cost_rating_chart(cost_summary: pd.DataFrame, output_dir: Path) -> Path:
    figure, axis = plt.subplots(figsize=(9, 5))
    sns.barplot(data=cost_summary, x="cost_category", y="average_rating", color="#ff9da7", ax=axis)
    axis.tick_params(axis="x", rotation=15)
    axis.set(title="Average Ratings by Cost Quartile", xlabel="Cost quartile (dataset-specific)", ylabel="Average rating")
    return _save_figure(figure, output_dir / "average_rating_by_cost_category.png")


def _votes_scatter(data: pd.DataFrame, output_dir: Path) -> Path:
    points = data.dropna(subset=["votes", "rating"])
    figure, axis = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=points, x="votes", y="rating", alpha=0.45, s=24, ax=axis, color="#4e79a7")
    axis.set(title="Customer Votes and Restaurant Ratings", xlabel="Votes", ylabel="Rating")
    return _save_figure(figure, output_dir / "votes_vs_rating.png")


def _availability_chart(data: pd.DataFrame, column: str, output_dir: Path) -> Path:
    available = data.loc[data[column].isin(["Yes", "No"])].dropna(subset=["rating"])
    figure, axis = plt.subplots(figsize=(8, 5))
    sns.boxplot(data=available, x=column, y="rating", order=["No", "Yes"], ax=axis, color="#9c755f")
    axis.set(title="Ratings by {0}".format(column.replace("_", " ")), xlabel=column.replace("_", " ").title(), ylabel="Rating")
    return _save_figure(figure, output_dir / "{0}_rating_comparison.png".format(column))


def _correlation_heatmap(data: pd.DataFrame, output_dir: Path) -> Optional[Path]:
    candidates = [column for column in ("rating", "votes", "cost_for_two") if column in data.columns]
    numeric = data[candidates].select_dtypes(include="number")
    numeric = numeric.loc[:, numeric.nunique(dropna=True) > 1]
    if numeric.shape[1] < 2:
        return None
    correlation = numeric.corr()
    figure, axis = plt.subplots(figsize=(7, 5))
    sns.heatmap(correlation, annot=True, cmap="vlag", center=0, fmt=".2f", ax=axis)
    axis.set(title="Correlation of Numeric Restaurant Variables")
    return _save_figure(figure, output_dir / "numeric_correlation_heatmap.png")


def generate_visualizations(
    analysis: Dict[str, object], output_dir: Path
) -> List[Path]:
    """Save only charts for which the cleaned data contains usable observations."""
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    data = analysis["data"]
    sns.set_theme(style="whitegrid", context="notebook")
    generated = []

    if data["rating"].notna().any():
        generated.append(_rating_histogram(data, destination))
    if "rating_category" in data and data["rating_category"].notna().any():
        generated.append(_category_chart(data, destination))
    if not analysis["top_rated"].empty:
        generated.append(_top_rated_chart(analysis["top_rated"], destination))
    if (
        not analysis["locations"].empty
        and analysis["locations"]["average_rating"].notna().any()
    ):
        generated.append(_location_chart(analysis["locations"], destination))
    if not analysis["common_cuisines"].empty:
        generated.append(_popular_cuisine_chart(analysis["common_cuisines"], destination))
    if (
        not analysis["rated_cuisines"].empty
        and analysis["rated_cuisines"]["average_rating"].notna().any()
    ):
        generated.append(_rated_cuisine_chart(analysis["rated_cuisines"], destination))
    if "cost_for_two" in data.columns and data["cost_for_two"].notna().any():
        generated.append(_cost_distribution(data, destination))
    if not analysis["cost_summary"].empty and analysis["cost_summary"]["average_rating"].notna().any():
        generated.append(_cost_rating_chart(analysis["cost_summary"], destination))
    if {"votes", "rating"}.issubset(data.columns) and data[["votes", "rating"]].dropna().shape[0]:
        generated.append(_votes_scatter(data, destination))
    for column in ("online_order", "book_table"):
        comparable_ratings = (
            data.loc[data[column].isin(["Yes", "No"]), "rating"].dropna()
            if column in data.columns
            else pd.Series(dtype="float64")
        )
        if not comparable_ratings.empty:
            generated.append(_availability_chart(data, column, destination))
    heatmap = _correlation_heatmap(data, destination)
    if heatmap is not None:
        generated.append(heatmap)
    return generated
