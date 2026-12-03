"""Run the restaurant EDA from the project root."""

import argparse
from pathlib import Path
from pprint import pprint

from src.data_cleaning import clean_restaurant_data
from src.data_loading import load_restaurant_data
from src.exploratory_analysis import analyze_restaurants
from src.visualization import generate_visualizations


PROJECT_ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze Bengaluru restaurant records.")
    parser.add_argument(
        "--input",
        type=Path,
        default=PROJECT_ROOT / "data" / "zomato.csv",
        help="Path to the locally supplied restaurant CSV (default: data/zomato.csv).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "visualizations",
        help="Directory for generated PNG visualizations.",
    )
    args = parser.parse_args()

    raw_data = load_restaurant_data(args.input)
    cleaned_data, cleaning_report = clean_restaurant_data(raw_data)
    analysis = analyze_restaurants(cleaned_data, cleaning_report)
    charts = generate_visualizations(analysis, args.output_dir)

    print("\nCleaning report:")
    pprint(cleaning_report)
    print("\nDataset overview:")
    pprint(analysis["overview"])
    print("\nRating summary:")
    pprint(analysis["rating_summary"])
    print("\nLocations with highest mean ratings (threshold applied):")
    print(analysis["locations"].head(10).to_string(index=False))
    print("\nMost common cuisines:")
    print(analysis["common_cuisines"].to_string(index=False))
    print("\nTop-rated records (minimum votes: 100):")
    print(analysis["top_rated"].head(10).to_string(index=False))
    print("\nComputed business observations:")
    if analysis["business_insights"]:
        for number, insight in enumerate(analysis["business_insights"], start=1):
            print("{0}. {1}".format(number, insight))
    else:
        print("Not enough available columns or observations to form supported insights.")
    print("\nGenerated charts:")
    if charts:
        for chart in charts:
            print(chart)
    else:
        print("No charts were generated because the required cleaned data was unavailable.")


if __name__ == "__main__":
    main()
