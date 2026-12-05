# %% Setup
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

DATA_FILE = Path(__file__).resolve().parent / "day.csv"
FIG_DIR = DATA_FILE.parent
DPI = 150
pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 20)

# UCI variable table: 1 winter, 2 spring, 3 summer, 4 fall
SEASON_NAMES = {1: "Winter", 2: "Spring", 3: "Summer", 4: "Fall"}
SEASON_ORDER = ["Winter", "Spring", "Summer", "Fall"]
WEATHER_LABELS = {
    1: "Clear or partly cloudy",
    2: "Mist or cloudy",
    3: "Light rain or snow",
    4: "Heavy rain or snow",
}
# temp = (t - t_min) / (t_max - t_min) with t_min = -8 and t_max = 39, so t = temp * 47 - 8
T_MIN, T_MAX = -8, 39


def save(fig, name):
    fig.savefig(FIG_DIR / name, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


# %% Load and check
df = pd.read_csv(DATA_FILE, parse_dates=["dteday"])
print("shape:", df.shape)
print("dteday dtype:", df["dteday"].dtype)
print("date range:", df["dteday"].min().date(), "to", df["dteday"].max().date())
print("missing values (total):", df.isna().sum().sum())
print("duplicate rows:", df.duplicated().sum())
print("duplicate dates:", df["dteday"].duplicated().sum())
print("days where cnt = casual + registered:", (df["cnt"] == df["casual"] + df["registered"]).sum(), "of", len(df))
print("days with hum = 0:", (df["hum"] == 0).sum(), df.loc[df["hum"] == 0, "dteday"].dt.strftime("%Y-%m-%d").tolist())

# %% Readable columns
df["season_name"] = df["season"].map(SEASON_NAMES)
df["weather"] = df["weathersit"].map(WEATHER_LABELS)
df["temp_c"] = df["temp"] * (T_MAX - T_MIN) + T_MIN
df["year"] = df["dteday"].dt.year
df["month"] = df["dteday"].dt.month

print(df[["dteday", "season", "season_name", "weathersit", "weather", "temp", "temp_c"]].head())
print("\nseason dates (first and last day of each season):")
print(df.groupby("season_name")["dteday"].agg(["min", "max", "count"]).reindex(SEASON_ORDER))
print("\nWinter days by month (season 1 runs from 21 December to 20 March):")
print(df[df["season_name"] == "Winter"].groupby("month")["dteday"].agg(["min", "max", "count"]))
print("\ndays per weather situation:")
print(df["weathersit"].value_counts().sort_index())
print("temp_c range: %.1f to %.1f" % (df["temp_c"].min(), df["temp_c"].max()))

# %% Descriptive statistics of cnt
cnt = df["cnt"]
q1, q3 = cnt.quantile([0.25, 0.75])
iqr = q3 - q1
lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
outside = df[(cnt < lower) | (cnt > upper)]
print("n days:", len(cnt))
print("mean: %.1f" % cnt.mean())
print("median: %.1f" % cnt.median())
print("std: %.1f" % cnt.std())
print("Q1: %.1f  Q3: %.1f  IQR: %.1f" % (q1, q3, iqr))
print("skew: %.2f" % cnt.skew())
print("fences: %.1f to %.1f" % (lower, upper))
print("days outside the fences:", len(outside))
print("min: %d on %s  max: %d on %s" % (cnt.min(), df.loc[cnt.idxmin(), "dteday"].date(), cnt.max(), df.loc[cnt.idxmax(), "dteday"].date()))
print("\nlowest 3 days:")
print(df.nsmallest(3, "cnt")[["dteday", "cnt", "season_name", "weather"]].to_string(index=False))

# %% F1 Distribution of daily rentals
by_year = df.groupby("year")["cnt"].median()
print("median daily rentals by year:", by_year.to_dict())

fig, ax = plt.subplots(figsize=(8, 4.5))
sns.histplot(data=df, x="cnt", bins=30, ax=ax)
ax.axvline(cnt.median(), color="black", linestyle="--", label=f"median {cnt.median():,.0f}")
ax.set_title(f"Daily rentals are spread wide: half of all days fall between {q1:,.0f} and {q3:,.0f} bikes")
ax.set_xlabel("Daily rentals (bikes per day)")
ax.set_ylabel("Number of days")
ax.legend()
save(fig, "fig1_daily_rentals_distribution.png")

# %% F2 Rentals by weather
weather = (
    df.groupby("weather")["cnt"]
    .agg(days="count", median="median", mean="mean")
    .reindex([label for label in WEATHER_LABELS.values() if label in set(df["weather"])])
)
print(weather.round(1))
clear, rain = weather.loc["Clear or partly cloudy", "median"], weather.loc["Light rain or snow", "median"]
print("light rain or snow median is %.1f%% lower than clear" % ((clear - rain) / clear * 100))
print("light rain or snow days per season:", df.loc[df["weathersit"] == 3, "season_name"].value_counts().to_dict())

fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.bar(weather.index, weather["median"], color="steelblue")
for bar, days in zip(bars, weather["days"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 80, f"n = {days} days", ha="center")
ax.set_ylim(0, weather["median"].max() * 1.15)
ax.set_title("Days with light rain or snow go with far fewer rentals")
ax.set_xlabel("Weather situation")
ax.set_ylabel("Median daily rentals (bikes per day)")
save(fig, "fig2_rentals_by_weather.png")

# %% F3 Temperature and rentals
r_all = df["temp_c"].corr(df["cnt"])
print("Pearson r temp_c vs cnt: %.2f (n = %d)" % (r_all, len(df)))

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.scatter(df["temp_c"], df["cnt"], alpha=0.5, s=15)
ax.set_title(f"Warmer days go with more rentals (r = {r_all:.2f}, n = {len(df)} days)")
ax.set_xlabel("Temperature (°C)")
ax.set_ylabel("Daily rentals (bikes per day)")
save(fig, "fig3_temperature_vs_rentals.png")

# %% F4 Monthly trend over two years
monthly = df.pivot_table(index="month", columns="year", values="cnt", aggfunc="sum")
print(monthly)
totals = df.groupby("year")["cnt"].sum()
print("days per year:", df.groupby("year").size().to_dict())
print("yearly totals:", totals.to_dict())
print("2012 vs 2011: %+.1f%%" % ((totals[2012] - totals[2011]) / totals[2011] * 100))
print("months where 2012 > 2011:", (monthly[2012] > monthly[2011]).sum(), "of 12")
for year in monthly.columns:
    print("peak month %d: %d with %d rentals" % (year, monthly[year].idxmax(), monthly[year].max()))

fig, ax = plt.subplots(figsize=(8, 4.5))
for year in monthly.columns:
    ax.plot(monthly.index, monthly[year], marker="o", label=str(year))
ax.set_ylim(0, monthly.max().max() * 1.1)
ax.set_xticks(range(1, 13))
ax.set_title("Every month of 2012 had more rentals than the same month of 2011")
ax.set_xlabel("Month (1 = January)")
ax.set_ylabel("Monthly rentals (bikes per month)")
ax.legend(title="Year")
save(fig, "fig4_monthly_rentals_trend.png")

# %% F5 Temperature and rentals inside each season (confounder check)
inside = pd.DataFrame({
    "days": df.groupby("season_name")["cnt"].count(),
    "r": df.groupby("season_name")[["temp_c", "cnt"]].apply(lambda g: g["temp_c"].corr(g["cnt"])),
}).reindex(SEASON_ORDER)
print(inside.round(2))
print("overall r: %.2f" % r_all)
inside_year = df.groupby(["year", "season_name"])[["temp_c", "cnt"]].apply(lambda g: g["temp_c"].corr(g["cnt"]))
print(inside_year.unstack()[SEASON_ORDER].round(2))

fig, axes = plt.subplots(1, 4, figsize=(16, 4.5), sharey=True)
for ax, season in zip(axes, SEASON_ORDER):
    sns.scatterplot(data=df[df["season_name"] == season], x="temp_c", y="cnt", hue="year", palette="deep", s=18, ax=ax)
    ax.set_title(f"{season}: r = {inside.loc[season, 'r']:.2f}, n = {inside.loc[season, 'days']} days")
    ax.set_xlabel("Temperature (°C)")
    ax.set_ylabel("Daily rentals (bikes per day)")
fig.suptitle("Inside each season the temperature link is weaker, and in summer it disappears", y=1.02)
save(fig, "fig5_temperature_by_season.png")

# %% AI prompt material: schema and summary only, no raw rows
original_columns = df.columns[:16]
print(df[original_columns].dtypes.to_string())
print(df[original_columns].describe().round(3).to_string())

# %% AI check: "Higher humidity causes fewer rentals"
print("columns exist:", all(column in df.columns for column in ["hum", "cnt"]))
print("Pearson r hum vs cnt: %.2f (n = %d)" % (df["hum"].corr(df["cnt"]), len(df)))
df["hum_band"] = pd.qcut(df["hum"], 4, labels=["lowest", "low", "high", "highest"])
print(df.groupby("hum_band", observed=True)["cnt"].agg(["count", "median"]))
print("median humidity by weather:", df.groupby("weather")["hum"].median().round(2).to_dict())
