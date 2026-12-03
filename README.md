# Zomato Bengaluru Restaurant Rating Analysis

## Project Overview

This project performs exploratory data analysis on historical Bengaluru restaurant records from Zomato. The goal is to examine how restaurant ratings vary across locations, cuisines, listed costs, customer votes, online ordering, and table booking.

The business questions explored include:

- Which Bengaluru locations and cuisines have the strongest average ratings?
- How does listed cost for two relate to restaurant ratings?
- Are customer vote counts associated with ratings?
- Do online ordering and table booking differ in average rating?
- How are ratings distributed across the dataset?

The project uses reusable Python functions for loading, cleaning, analysis, and visualization. It is structured as a portfolio-friendly example of an end-to-end data analysis workflow.

## Dataset

The source is a historical Zomato Bengaluru restaurants dataset, described as reflecting data available through 15 March 2019. It contains 51,717 restaurant records, 8,792 unique restaurant names, and 93 unique locations after cleaning.

This data is **historical restaurant data**, not a current snapshot of Zomato listings. Prices, ratings, availability, and restaurant operations may have changed since the data was collected.

The analysis uses the authorized local CSV at `data/zomato.csv`. The CSV is not included or redistributed in this repository.

### Dataset Fields Used

The analysis uses fields such as:

- Restaurant name, location, and cuisine
- Rating and vote count
- Listed cost for two
- Online ordering availability
- Table booking availability

## Tools and Technologies

- **Python** for the analysis workflow
- **Pandas** for data cleaning and aggregation
- **NumPy** for numerical operations
- **Matplotlib** and **Seaborn** for charts
- **Jupyter Notebook** for an interactive view of the analysis

The command-line workflow is implemented in `main.py`, with reusable logic in the `src/` package.

## Analysis Performed

The analysis includes:

1. **Data cleaning**
   - Standardized column names and text values
   - Parsed ratings and cost values
   - Converted missing or invalid values to missing data
   - Normalized the Yes/No service fields
   - Removed exact duplicate rows

2. **Rating analysis**
   - Examined rating distribution, summary statistics, and rating categories
   - Identified highly rated restaurant records with at least 100 votes

3. **Location and cuisine analysis**
   - Compared average ratings by location and cuisine
   - Applied minimum rated-record thresholds for location and cuisine comparisons
   - Split multi-cuisine restaurant records into individual cuisine categories

4. **Cost analysis**
   - Calculated the average and distribution of listed cost for two
   - Compared average ratings across dataset-specific cost quartiles

5. **Engagement analysis**
   - Measured the Pearson correlation between votes and ratings
   - Compared highly and less frequently voted records

6. **Service-option analysis**
   - Compared ratings for restaurants offering and not offering online ordering
   - Compared ratings for restaurants offering and not offering table booking

## Key Findings

All figures below are from the generated analysis using the local historical dataset.

- **Lavelle Road** had the highest average rating among locations meeting the analysis threshold: **4.14**, across **487 rated records**.
- **African cuisine** had the highest average rating among cuisines meeting the analysis threshold: **4.52**, across **17 rated records**.
- The **average listed cost for two** was **555.43** across **51,371 records** with a parseable cost.
- The **highest-cost quartile** had an average rating of **3.95**, while the **lowest-cost quartile** had an average rating of **3.57**.
- **Votes and ratings** had a Pearson correlation of **0.434** across **41,665 complete records**.
- Restaurants offering **online ordering** averaged **3.72**, compared with **3.66** for those not offering it.
- Restaurants offering **table booking** averaged **4.14**, compared with **3.62** for those not offering it.

## Visualizations

### Rating Distribution

![Distribution of restaurant ratings](visualizations/rating_distribution.png)

**Figure:** Distribution of valid restaurant ratings in the historical dataset.

### Ratings by Location

![Average ratings by location](visualizations/average_rating_by_location.png)

**Figure:** Locations with the highest average ratings after applying the location rated-record threshold.

### Ratings by Cuisine

![Average ratings by cuisine](visualizations/average_rating_by_cuisine.png)

**Figure:** Average ratings for cuisines with at least 10 valid rated records.

### Cost Distribution

![Distribution of listed cost for two](visualizations/cost_distribution.png)

**Figure:** Distribution of parseable listed costs for two people.

### Ratings by Cost Quartile

![Average ratings by cost category](visualizations/average_rating_by_cost_category.png)

**Figure:** Dataset-specific cost quartiles compared by average restaurant rating.

### Votes and Ratings

![Votes versus ratings](visualizations/votes_vs_rating.png)

**Figure:** Relationship between customer vote counts and restaurant ratings.

### Online Ordering Comparison

![Online ordering rating comparison](visualizations/online_order_rating_comparison.png)

**Figure:** Rating distributions for restaurants that do and do not offer online ordering.

### Table Booking Comparison

![Table booking rating comparison](visualizations/book_table_rating_comparison.png)

**Figure:** Rating distributions for restaurants that do and do not offer table booking.

### Numeric Variable Correlations

![Numeric correlation heatmap](visualizations/numeric_correlation_heatmap.png)

**Figure:** Pairwise correlations among available numeric variables in the cleaned dataset.

## How to Run

### 1. Clone or Open the Project

Open a terminal in the project directory.

### 2. Create and Activate a Virtual Environment

On Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Place the Dataset

Keep the authorized historical CSV at:

```text
data/zomato.csv
```

The project can also use another CSV by providing an input path:

```powershell
python main.py --input "C:\path\to\authorized_restaurant_data.csv"
```

### 5. Run the Analysis

```powershell
python main.py
```

The script cleans the data, prints analysis summaries, and generates or refreshes PNG charts in `visualizations/`.

### 6. Open the Notebook

```powershell
jupyter notebook notebooks\restaurant_rating_analysis.ipynb
```

Run the notebook from the project root so that it uses the local `src/` modules and relative data paths consistently.

### 7. Run the Tests

```powershell
python -m unittest discover -s tests
```

## Project Structure

```text
zomato_rating_analysis/
├── data/
│   ├── README.md
│   └── zomato.csv
├── notebooks/
│   └── restaurant_rating_analysis.ipynb
├── src/
│   ├── data_loading.py
│   ├── data_cleaning.py
│   ├── exploratory_analysis.py
│   └── visualization.py
├── tests/
│   ├── test_data_cleaning.py
│   └── test_exploratory_analysis.py
├── visualizations/
├── main.py
├── requirements.txt
└── README.md
```

## Limitations

- **Missing values:** Rating and other field missingness remains in the analysis. Missing values are not imputed. The cleaned dataset has 10,052 missing rating values and 346 missing cost-for-two values.
- **Historical data:** The dataset reflects 2019 or earlier information and should not be interpreted as current Bengaluru restaurant performance.
- **Sample-size differences:** Location, cuisine, cost, and service groups contain different numbers of records. Larger and smaller groups should not be considered directly comparable without accounting for sample size.
- **Correlation versus causation:** The vote-rating Pearson correlation of 0.434 describes an association. It does not show that votes cause higher ratings or that ratings cause more votes.
- **Observational comparisons:** Online ordering, table booking, location, cuisine, and cost comparisons are descriptive and do not establish causal effects.
- **Threshold choices:** Location and cuisine comparisons require at least 10 valid ratings, and top-rated records use a 100-vote filter. These thresholds shape which records appear in the charts.
- **Restaurant records:** The dataset contains 51,717 restaurant records but only 8,792 unique names; repeated names may represent separate locations or records rather than distinct restaurant brands.

## Skills Demonstrated

- Data cleaning and preprocessing
- Exploratory data analysis
- Rating, location, cuisine, cost, and engagement analysis
- Data visualization with Matplotlib and Seaborn
- Business insight generation
- Python script and Jupyter Notebook workflows
- Reusable, modular project organization

## Author

**Rakshitha A J** — Data Analytics, AI/ML
