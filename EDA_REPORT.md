# EDA Report: Daily Bike Rentals, Washington D.C., 2011-2012

**Summary.** Across 731 days the median was 4,548 rentals a day. Every month of 2012 beat the same month of 2011 (+64.9% for the year). Warmer days went with more rentals (r = 0.63), but inside each season that link is weaker. Light rain or snow days had a 62.5% lower median than clear days. All findings are exploratory associations.

Data: Fanaee-T, H. (2013). Bike Sharing [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894 (CC BY 4.0), file `day.csv`.

## 1. Business question and plan

- **Request (Operations Manager):** "Rentals go up and down and I do not know why. Help me plan bike rebalancing and maintenance for the next quarter."
- **Decision:** when and in which weather to have most bikes ready, and which low-demand periods suit maintenance.
- **Metric:** daily rentals = `cnt`, the bikes rented in one day; `cnt = casual + registered`.
- **Questions:**
  1. How is daily `cnt` distributed over 2011-2012, and how many days fall outside the 1.5 x IQR fences?
  2. How does median `cnt` compare between weather situations over the 731 days?
  3. How does `cnt` relate to `temp_c` across the 731 days?
  4. How did each month's total rentals in 2012 compare with the same month in 2011?
  5. Does the `temp_c` and `cnt` relationship still hold inside each season?

## 2. Data

- `day.csv` was loaded with `dteday` parsed as a date. Shape 731 x 16, from 2011-01-01 to 2012-12-31; 0 missing values, 0 duplicate rows, 0 duplicate dates. `cnt = casual + registered` on 731 of 731 days.
- Added columns (no value changed, no row removed):
  - `season_name`: `1 Winter, 2 Spring, 3 Summer, 4 Fall` (UCI table; season 1 runs from 21 December to 20 March).
  - `weather` from `weathersit`: `1 Clear or partly cloudy, 2 Mist or cloudy, 3 Light rain or snow, 4 Heavy rain or snow` (code 4 never occurs).
  - `temp_c = temp x 47 - 8`, the reverse of the UCI scaling with t_min = -8 and t_max = 39; range -5.2 to 32.5 °C.
  - `year` and `month` from `dteday`.
- One day (2011-03-10) has `hum = 0`, which is not believable. It was kept: its rentals are real, and `hum` is only used in the AI check.

| `cnt` (n = 731) | Mean | Median | Std | Q1 | Q3 | IQR | Skew | Fences |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| | 4,504.3 | 4,548.0 | 1,937.2 | 3,152.0 | 5,956.0 | 2,804.0 | -0.05 | -1,054.0 to 10,162.0 |

- **Outliers:** 0 days are outside the fences, so all days are kept. The lowest day (22 on 2012-10-29, light rain or snow) is inside the fences and is a real low-demand day.
- **What to report:** the mean is close to the median and the skew is near 0. Still, the median and IQR are the safer headline numbers, since the file mixes two years at very different levels (F1).

## 3. Findings

**F1. Half of all days had between 3,152 and 5,956 rentals.**
- Evidence: median 4,548, IQR 2,804, range 22 to 8,714; n = 731 days.
- Figure `fig1_daily_rentals_distribution.png` (histogram) · cell `F1 Distribution of daily rentals` · EXPLORATORY.
- Caveat: two years are mixed (median 3,740 in 2011 against 5,927 in 2012), so part of the spread is the year.

**F2. Light rain or snow days go with far fewer rentals than clear days.**
- Evidence: median 1,817 (n = 21 days) against 4,844 for clear or partly cloudy (n = 463), 62.5% lower; mist or cloudy 4,040 (n = 247).
- Figure `fig2_rentals_by_weather.png` (bar chart) · cell `F2 Rentals by weather` · EXPLORATORY.
- Caveat: only 21 rain or snow days, 10 of them in Fall, so season may be part of the gap.

**F3. Warmer days are associated with more rentals.**
- Evidence: Pearson r = 0.63 between `temp_c` and `cnt`; n = 731 days.
- Figure `fig3_temperature_vs_rentals.png` (scatter plot) · cell `F3 Temperature and rentals` · EXPLORATORY.
- Caveat: the points level off on the warmest days, and temperature moves with season and year (F5).

**F4. Every month of 2012 had more rentals than the same month of 2011.**
- Evidence: 12 of 12 months higher; total 1,243,103 (2011, n = 365 days) against 2,049,576 (2012, n = 366), +64.9%. Peak month: June 2011 (143,512), September 2012 (218,573).
- Figure `fig4_monthly_rentals_trend.png` (line chart) · cell `F4 Monthly trend over two years` · EXPLORATORY.
- Caveat: two years are too few for a lasting trend, and the file has no fleet or station counts to separate system growth from demand.

**F5. Comparing like with like, the temperature link is weaker inside each season and gone in summer.**
- Evidence: overall r = 0.63; inside each season r = 0.67 Winter (n = 181), 0.48 Spring (n = 184), -0.03 Summer (n = 188), 0.40 Fall (n = 178).
- Figure `fig5_temperature_by_season.png` (scatter plots per season) · cell `F5 Temperature and rentals inside each season (confounder check)` · EXPLORATORY.
- Caveat: season is a likely confounder, since it moves with both temperature and rentals; year is another (summer r is 0.02 in 2011 and -0.33 in 2012).

## 4. AI check and findings log

I used Claude (Anthropic) for this check. It received only the column names, dtypes and `describe()` summary from the cell `AI prompt material`, never raw rows, and was asked for 5 hypotheses with the columns each uses.

- **AI claim (copied unchanged):** "Higher humidity causes fewer rentals (uses hum, cnt)."
- **Columns exist?** Yes, `hum` and `cnt`.
- **Numbers and n?** Weak: r = -0.10 (n = 731). Median rentals by humidity quarter are 4,587, 4,762.5, 4,710.5 and 4,035 (n = 184, 182, 182, 183), so only the most humid quarter is lower. Median `hum` is 0.89 on light rain or snow days against 0.57 on clear days, so weather is a likely confounder.
- **Wording?** Overclaims: "causes" is causal language for observational data.
- **Verdict:** Not supported.

| ID | Claim | Evidence | Status |
|---|---|---|---|
| F1 | Half of days between 3,152 and 5,956 rentals | median 4,548, n = 731 | Exploratory |
| F2 | Light rain or snow goes with fewer rentals | 1,817 (n = 21) vs 4,844 (n = 463) | Exploratory: small group |
| F3 | Warmer days go with more rentals | r = 0.63, n = 731 | Exploratory: association |
| F4 | Each month of 2012 above 2011 | 12 of 12 months, +64.9% | Exploratory: two years |
| F5 | Temperature link weaker inside seasons | r -0.03 to 0.67 by season | Exploratory: confounder |
| AI | "Higher humidity causes fewer rentals" | r = -0.10, n = 731 | Not supported |

## Limitations

1. Observational data: no finding shows what would happen if something changed.
2. Two years from one city, so patterns may not repeat elsewhere or later.
3. Small, uneven weather groups: 21 light rain or snow days and 0 heavy rain or snow days.
4. Daily totals hide the hour of day, which matters for rebalancing.

## Next steps

1. Check whether F3 and F5 hold in `hour.csv` at the same hours of the day.
2. Ask the operator for monthly fleet and station counts to check whether the F4 increase goes with a larger system.

## 5. How to reproduce

Keep `eda_bike.py` and `day.csv` in one folder and run `python eda_bike.py` there (`python3` on macOS or Linux). It prints every number above and saves the five figures. Tested with Python 3.13, pandas 2.2.3, Matplotlib 3.11 and Seaborn 0.13.2.
