# New York City Real Estate Sample Analysis

This repo contains a tiny, synthetic dataset and a companion Python script that
demonstrates how to perform an exploratory analysis of New York City real estate
transactions. Use it as a template for learning, a workshop exercise, or a
starting point for a larger project that uses real market data.


## What?s Included

- `data/nyc_real_estate_sample.csv`: 20 fabricated transactions spanning the
  five boroughs with property- and listing-level attributes.
- `analysis/nyc_real_estate_analysis.py`: A concise end-to-end analysis script
  built with pandas. It covers feature engineering, descriptive statistics,
  borough and neighborhood rollups, and an optional plotting routine.
- `requirements.txt`: Minimal dependencies required to run the script and
  generate the example charts.


## Quick Start

```bash
# 1. Create an isolated environment (recommended)
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the analysis
python analysis/nyc_real_estate_analysis.py

# 4. (Optional) Generate charts
python -c "from analysis.nyc_real_estate_analysis import plot_examples, engineer_features, load_data; plot_examples(engineer_features(load_data()))"
```

Running the script prints the key tables directly to the console. Enabling the
plotting helper will save PNGs in a local `figures/` folder showing:

- Median sale price by borough.
- Distribution of the sale-to-list price ratio.
- Relationship between square footage and sale price, colored by borough.


## Interpreting the Sample Output

Because the dataset is synthetic, the absolute numbers are illustrative rather
than precise, but the workflow mirrors a real-world exploratory analysis:

- **Market Summary**: Highlights central tendency and extrema for the numeric
  features while exposing the sale-to-list ratio spread.
- **Borough Rollups**: Surfaces pricing tiers (e.g., Manhattan and select
  Brooklyn neighborhoods leading the sample) and how quickly properties move.
- **Neighborhood Spotlight**: Identifies the highest-priced pockets by median
  sale price and tracks price-per-square-foot dynamics.
- **Monthly Trend**: Groups transactions by closing month to show how median
  pricing and marketing time evolve over the year.


## Customize the Analysis

- Swap in real data by replacing `data/nyc_real_estate_sample.csv` with your
  own file (ensure the column names remain or update the script accordingly).
- Extend `engineer_features` to capture additional metrics such as capitalization
  rates, renovation flags, or walkability scores.
- Add predictive modeling by introducing libraries like `scikit-learn` and
  building regression models on top of the engineered dataset.
- Convert the workflow into a notebook if you prefer a cell-based exploration ?
  the functions in `analysis/nyc_real_estate_analysis.py` are notebook-friendly.


## Next Steps

Looking for real NYC housing data? Explore the NYC Department of Finance ACRIS
records, the NYC Open Data portal, or syndicated sources (StreetEasy, Redfin)
and adapt the schema used in this sample for rapid experimentation.
