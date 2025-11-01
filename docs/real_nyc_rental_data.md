# NYC Rental Apartment Data (2023/2024)

This guide explains how to replicate the real-data analysis pipeline introduced in
`analysis/nyc_rental_market_acs.py` and how to incorporate FY2024 Fair Market
Rent data once you obtain it from HUD.


## 1. Pull 2022/2023 ACS Rental Metrics (Official Census Data)

The script sources borough-level rental statistics from the U.S. Census Bureau?s
American Community Survey (ACS) 1-year API. Metrics include median gross rent,
median contract rent, total renter households, and cost-burden rates.

```bash
# (Optional) avoid throttling by supplying your personal Census API key
export CENSUS_API_KEY=your_key

# Install the required packages if you have not already
pip install -r requirements.txt

# Run the pipeline (outputs land in data/processed/)
python analysis/nyc_rental_market_acs.py
```

Outputs:

- `data/processed/nyc_rental_metrics_acs_2023.csv`
- `data/processed/nyc_rental_metrics_yoy_2022_to_2023.csv`


## 2. Enrich With FY2024 HUD Fair Market Rents

HUD publishes annual Fair Market Rent (FMR) schedules that can serve as a proxy
for 2024 rent levels. Download the latest CSV from the ?Download Data? section
on [huduser.gov/fmr](https://www.huduser.gov/portal/datasets/fmr.html) and move
it into `data/external/`.

Once the file is in place, implement the
`augment_with_hud_fmr` function in `analysis/nyc_rental_market_acs.py` to join
the HUD values with the ACS outputs. Suggested steps:

1. Identify the ZIP, county, or HUD region columns available in the CSV.
2. Subset the rows to the five NYC counties (FIPS 005, 047, 061, 081, 085) or
   their corresponding HUD identifiers.
3. Merge the FMR figures (e.g., 0- to 4-bedroom rents) onto the ACS summary
   table using borough mappings.
4. Add new columns such as `fmr_2br_2024` to the summary export and recompute
   year-over-year changes if needed.


## 3. Additional Data Sources for 2024 Rentals

- **StreetEasy / Zillow / Redfin**: These platforms publish monthly or quarterly
  asking rent series. They often require manual CSV downloads or API tokens.
- **NYC Open Data**: Monitor HPD/DOF datasets for refreshed legal rent
  registrations, housing lotteries, or rent-stabilized disclosures.
- **ACS 2024 Release**: When the 2024 ACS 1-year data becomes available (usually
  Q4 2025), update the `target_year` and `compare_with` parameters in
  `run_analysis` to extend the historical comparison.
