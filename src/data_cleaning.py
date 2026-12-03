"""Column normalization and conservative data cleaning."""

import re
from collections import Counter
from typing import Dict, Optional, Tuple

import numpy as np
import pandas as pd


_COLUMN_ALIASES = {
    "rate": "rating",
    "approx_cost_for_two_people": "cost_for_two",
    "approx_cost_for_two": "cost_for_two",
    "average_cost_for_two": "cost_for_two",
}
_RATING_PATTERN = re.compile(
    r"^\s*(\d+(?:\.\d+)?)\s*(?:/\s*(\d+(?:\.\d+)?))?\s*$"
)
_NUMBER_PATTERN = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")
_RATING_CATEGORY_LABELS = [
    "Low (<40% of scale)",
    "Below average (40-<60%)",
    "Average (60-<80%)",
    "Good (80-<90%)",
    "Excellent (>=90%)",
]


def normalize_column_name(column: object) -> str:
    """Create a stable snake_case name while preserving the source meaning."""
    normalized = re.sub(r"[^a-z0-9]+", "_", str(column).strip().lower()).strip("_")
    return _COLUMN_ALIASES.get(normalized, normalized)


def _is_missing(value: object) -> bool:
    return bool(pd.isna(value))


def _parse_rating(value: object) -> Tuple[Optional[float], Optional[float]]:
    """Return a rating and an optional explicit denominator such as 5."""
    if _is_missing(value):
        return None, None
    match = _RATING_PATTERN.fullmatch(str(value).strip())
    if not match:
        return None, None
    score = float(match.group(1))
    denominator = float(match.group(2)) if match.group(2) else None
    return score, denominator


def _parse_cost(value: object) -> Optional[float]:
    """Parse one numeric amount without accidentally concatenating ranges."""
    if _is_missing(value):
        return None
    text = str(value).strip()
    matches = _NUMBER_PATTERN.findall(text)
    if len(matches) != 1:
        return None
    try:
        return float(matches[0].replace(",", ""))
    except ValueError:
        return None


def _normalize_binary_value(value: object) -> object:
    if _is_missing(value):
        return pd.NA
    text = str(value).strip()
    normalized = text.casefold()
    if normalized in {"yes", "y", "true", "1"}:
        return "Yes"
    if normalized in {"no", "n", "false", "0"}:
        return "No"
    return text


def _clean_rating_column(data: pd.DataFrame) -> Dict[str, object]:
    parsed = data["rating"].map(_parse_rating)
    scores = [item[0] for item in parsed]
    denominators = [item[1] for item in parsed if item[1] is not None and item[1] > 0]
    denominator_counts = Counter(denominators)

    if denominator_counts:
        rating_scale = sorted(
            denominator_counts,
            key=lambda denominator: (-denominator_counts[denominator], denominator),
        )[0]
        scale_source = "most common explicit denominator in rating values"
    else:
        observed_scores = [score for score in scores if score is not None and score >= 0]
        observed_maximum = max(observed_scores) if observed_scores else None
        rating_scale = observed_maximum if observed_maximum and observed_maximum > 0 else None
        scale_source = (
            "maximum observed non-negative rating; the source does not state a scale"
            if observed_maximum is not None and observed_maximum > 0
            else "unavailable because there are no parseable ratings"
        )

    cleaned_scores = []
    out_of_scale = 0
    inconsistent_denominators = 0
    for (score, denominator) in parsed:
        if score is None or rating_scale is None:
            cleaned_scores.append(np.nan)
            continue
        if denominator is not None:
            if denominator <= 0:
                cleaned_scores.append(np.nan)
                out_of_scale += 1
                continue
            if denominator != rating_scale:
                inconsistent_denominators += 1
            score = score * rating_scale / denominator
        if score < 0 or score > rating_scale:
            cleaned_scores.append(np.nan)
            out_of_scale += 1
        else:
            cleaned_scores.append(score)

    data["rating"] = pd.Series(cleaned_scores, index=data.index, dtype="float64")
    if rating_scale is not None:
        scale_epsilon = max(1e-9, rating_scale * 1e-9)
        bins = [
            0,
            rating_scale * 0.4,
            rating_scale * 0.6,
            rating_scale * 0.8,
            rating_scale * 0.9,
            rating_scale + scale_epsilon,
        ]
        data["rating_category"] = pd.cut(
            data["rating"],
            bins=bins,
            labels=_RATING_CATEGORY_LABELS,
            right=False,
            include_lowest=True,
        )
    else:
        data["rating_category"] = pd.Series(pd.NA, index=data.index, dtype="string")

    return {
        "rating_scale": rating_scale,
        "rating_scale_source": scale_source,
        "rating_category_thresholds": (
            "Low <40%; below average 40-<60%; average 60-<80%; "
            "good 80-<90%; excellent >=90% of the inferred/observed scale."
        ),
        "ratings_outside_scale_set_missing": out_of_scale,
        "ratings_with_non_modal_denominators": inconsistent_denominators,
    }


def clean_restaurant_data(
    raw_data: pd.DataFrame,
) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Normalize columns and values, preserving missing values and reporting changes."""
    data = raw_data.copy()
    original_rows = len(data)
    normalized_columns = [normalize_column_name(column) for column in data.columns]
    if len(set(normalized_columns)) != len(normalized_columns):
        duplicates = sorted(
            {
                column
                for column in normalized_columns
                if normalized_columns.count(column) > 1
            }
        )
        raise ValueError(
            "Column-name normalization produced duplicate columns: "
            + ", ".join(duplicates)
        )
    data.columns = normalized_columns

    for column in data.select_dtypes(include=["object", "string"]).columns:
        data[column] = data[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )
        data[column] = data[column].replace(r"^\s*$", pd.NA, regex=True)

    duplicate_rows = int(data.duplicated().sum())
    data = data.drop_duplicates().copy()

    missing_names_removed = 0
    if "name" in data.columns:
        missing_names_removed = int(data["name"].isna().sum())
        data = data.loc[data["name"].notna()].copy()

    rating_report = {}
    if "rating" in data.columns:
        rating_report = _clean_rating_column(data)

    if "cost_for_two" in data.columns:
        data["cost_for_two"] = pd.to_numeric(
            data["cost_for_two"].map(_parse_cost), errors="coerce"
        )
        data.loc[data["cost_for_two"] < 0, "cost_for_two"] = np.nan

    if "votes" in data.columns:
        data["votes"] = pd.to_numeric(data["votes"], errors="coerce")
        data.loc[data["votes"] < 0, "votes"] = np.nan

    for column in ("location", "listed_in_city", "cuisines"):
        if column in data.columns:
            data[column] = data[column].map(
                lambda value: value.casefold() if isinstance(value, str) else value
            )

    for column in ("online_order", "book_table"):
        if column in data.columns:
            data[column] = data[column].map(_normalize_binary_value)

    report = {
        "input_rows": original_rows,
        "duplicate_rows_removed": duplicate_rows,
        "missing_name_rows_removed": missing_names_removed,
        "rows_after_cleaning": len(data),
        "missing_values_after_cleaning": {
            column: int(count)
            for column, count in data.isna().sum().items()
            if count > 0
        },
        **rating_report,
    }
    return data.reset_index(drop=True), report
