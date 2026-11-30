# =============================================================================
# PROJECT NAME : IGN Game Reviews Analysis  (Day-17 Analytics Tasks - Q2)
# DATASET      : ign.csv  (IGN video-game reviews: title, platform, score,
#                          genre, editors_choice, release date, ...)
# FOLDER SETUP :
#     Project2_IGN/
#         ├── ign.csv          <- the dataset (same folder as this file)
#         ├── main.py          <- this file
#         ├── graphs/          <- all graph images are saved here
#         └── PDF report
# =============================================================================


# =============================================================================
# IMPORTS USED
# =============================================================================
import os                          # os       -> create the "graphs" folder and build file paths
import pandas as pd                # pandas   -> load CSV, clean data, group, filter, aggregate
import numpy as np                 # numpy    -> convert to arrays, np.diff() for yearly growth
import matplotlib                  # matplotlib (base) -> choose the backend below
matplotlib.use("Agg")              # "Agg" backend draws straight to files, so the script
                                   # runs without opening windows (safe on any machine)
import matplotlib.pyplot as plt    # pyplot   -> line / bar / pie / histogram + savefig


# -----------------------------------------------------------------------------
# Common setup: locate the CSV and make sure the graphs folder exists.
# Using the folder of main.py means the script works from any location.
# -----------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "ign.csv")
GRAPH_DIR = os.path.join(BASE_DIR, "graphs")
os.makedirs(GRAPH_DIR, exist_ok=True)          # exist_ok -> no error if it already exists


def save_graph(filename):
    """Save the current figure inside the graphs folder, then close it.
    tight_layout() stops labels from being cut off; close() frees memory
    so the next graph starts on a clean canvas."""
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, filename), dpi=150)
    plt.close()


# =============================================================================
# SCENARIO 1 : Data Loading & Preprocessing
# =============================================================================
""" You are given the ign.csv dataset containing game reviews. 
Tasks: 
1. Load the dataset using Pandas. 
2. Display: 
○ First 5 rows (head()) 
○ Last 5 rows (tail()) 
○ Shape of dataset 
3. Remove the unnecessary column: 
○ "Unnamed: 0" (index column) 
4. Check for missing values in: 
○ score, genre, platform 
5. Handle missing values: 
○ Fill numeric column score with mean 
○ Fill categorical column genre with mode 
6. Ensure correct data types: 
○ score → float 
○ release_year, release_month, release_day → integer. """

print("=" * 70)
print("SCENARIO 1: Data Loading & Preprocessing")
print("=" * 70)

# 1. Load the dataset using Pandas
df = pd.read_csv(CSV_PATH)

# 2. Display first 5 rows, last 5 rows and the shape (rows, columns)
print("\nFirst 5 rows:\n", df.head())
print("\nLast 5 rows:\n", df.tail())
print("\nShape of dataset (rows, columns):", df.shape)

# 3. Remove the unnecessary index column "Unnamed: 0"
#    (it was created when the CSV was saved with its index; it adds no information)
df = df.drop(columns=["Unnamed: 0"])

# 4. Check missing values in score, genre, platform
print("\nMissing values before cleaning:")
print(df[["score", "genre", "platform"]].isnull().sum())

# 5. Handle missing values
#    - numeric column  "score" -> fill with the MEAN
#    - categorical     "genre" -> fill with the MODE (most frequent value)
#      mode() returns a Series (there could be ties), so [0] picks the first one.
df["score"] = df["score"].fillna(df["score"].mean())
df["genre"] = df["genre"].fillna(df["genre"].mode()[0])

print("\nMissing values after cleaning:")
print(df[["score", "genre", "platform"]].isnull().sum())

# 6. Ensure correct data types
#    score -> float ; release_year / month / day -> integer
df["score"] = df["score"].astype(float)
df[["release_year", "release_month", "release_day"]] = (
    df[["release_year", "release_month", "release_day"]].astype(int)
)
print("\nData types after conversion:\n", df.dtypes)


# =============================================================================
# SCENARIO 2 : Line Graph (Score Trend) + Save
# =============================================================================
""" You want to analyze how game scores change over time. 
Tasks: 
1. Group data by release_year. 
2. Calculate average score per year using Pandas. 
3. Convert results into NumPy arrays. 
4. Plot a line graph: 
○ X-axis → release_year 
○ Y-axis → average score 
5. Add: 
○ Title: "Average Game Score Over Years" 
○ Axis labels 
6. Save the graph: plt.savefig("avg_score_trend.png") """

print("\n" + "=" * 70)
print("SCENARIO 2: Average Game Score Over Years")
print("=" * 70)

# 1 & 2. Group by release_year and calculate the average score per year
avg_score_year = df.groupby("release_year")["score"].mean()
print(avg_score_year.head())

# 3. Convert the results into NumPy arrays
#    .index -> the years (x values) ; .values -> the averages (y values)
years = avg_score_year.index.to_numpy()
avg_scores = avg_score_year.to_numpy()

# 4 & 5. Plot the line graph with title and axis labels
plt.figure(figsize=(10, 5))
plt.plot(years, avg_scores, marker="o", color="tab:blue")
plt.title("Average Game Score Over Years")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(True, alpha=0.3)

# 6. Save the graph
save_graph("avg_score_trend.png")        # equals plt.savefig("avg_score_trend.png")


# =============================================================================
# SCENARIO 3 : Filtering + Bar Chart + Save
# =============================================================================
""" You want to compare top platforms. 
Tasks: 
1. Filter dataset where: 
○ score > 7 
2. Count number of high-rated games per platform. 
3. Select top 10 platforms using Pandas. 
4. Convert data into NumPy arrays. 
5. Plot a bar chart: 
○ X-axis → platform 
○ Y-axis → count of games 
6. Rotate x-axis labels for readability. 
Save the graph: plt.savefig("top_platforms_bar.png") """

print("\n" + "=" * 70)
print("SCENARIO 3: Top 10 Platforms with High-Rated Games (score > 7)")
print("=" * 70)

# 1. Filter the dataset where score > 7
high_rated = df[df["score"] > 7]

# 2. Count number of high-rated games per platform
platform_counts = high_rated["platform"].value_counts()

# 3. Select the top 10 platforms (value_counts is already sorted high -> low)
top_platforms = platform_counts.head(10)
print(top_platforms)

# 4. Convert the data into NumPy arrays
platform_names = top_platforms.index.to_numpy()
platform_values = top_platforms.to_numpy()

# 5 & 6. Bar chart; rotate x labels so long platform names don't overlap
plt.figure(figsize=(11, 6))
plt.bar(platform_names, platform_values, color="tab:green")
plt.title("Top 10 Platforms by Number of High-Rated Games (score > 7)")
plt.xlabel("Platform")
plt.ylabel("Count of Games")
plt.xticks(rotation=45, ha="right")      # rotate labels 45 degrees for readability
save_graph("top_platforms_bar.png")


# =============================================================================
# SCENARIO 4 : Aggregation + Pie Chart + Save
# =============================================================================
""" You want to analyze genre distribution. 
Tasks: 
1. Count the number of games per genre. 
2. Select top 5 genres using Pandas. 
3. Prepare labels and values. 
4. Plot a pie chart: 
○ Labels → genre 
○ Values → count 
5. Add percentage labels (autopct). 
Save the graph: plt.savefig("genre_distribution.png") """

print("\n" + "=" * 70)
print("SCENARIO 4: Genre Distribution (Top 5)")
print("=" * 70)

# 1 & 2. Count games per genre and keep the top 5
top_genres = df["genre"].value_counts().head(5)
print(top_genres)

# 3. Prepare labels (genre names) and values (counts)
genre_labels = top_genres.index.to_numpy()
genre_values = top_genres.to_numpy()

# 4 & 5. Pie chart with percentage labels
#        autopct="%1.1f%%" prints each slice's share with one decimal place
plt.figure(figsize=(8, 8))
plt.pie(genre_values, labels=genre_labels, autopct="%1.1f%%", startangle=90)
plt.title("Top 5 Genres Distribution")
save_graph("genre_distribution.png")


# =============================================================================
# SCENARIO 5 : Advanced Analysis + Multiple Graphs
# =============================================================================
""" You are asked to perform a detailed analysis of review patterns. 
Part 1: Feature Engineering 
1. Create a new column: 
○ score_category: 
■ score >= 9 → "Excellent" 
■ 7 <= score < 9 → "Good" 
■ < 7 → "Average" 
2. Convert editors_choice: 
○ Y → 1, N → 0 

Part 2: NumPy Analysis 
3. Use NumPy to: 
○ Calculate yearly score growth using np.diff() on average yearly scores 

Part 3: Visualizations 
Line Graph 
4. Plot trend of: 
○ Average score per release_year 

Stacked Bar Chart 
5. Show count of: 
○ score_category per release_year 

Histogram 
6. Plot distribution of: 
○ score 

Part 4: Save All Graphs 
plt.savefig("score_trend.png") 
plt.savefig("score_category_stacked.png") 
plt.savefig("score_distribution.png") 

Part 5: Insights 
Identify: 
● Which years had highest scores 
● Whether high scores increased over time 
● If editors_choice correlates with high scores."""

print("\n" + "=" * 70)
print("SCENARIO 5: Advanced Analysis of Review Patterns")
print("=" * 70)

# ---------------- Part 1: Feature Engineering ----------------
# 1. score_category: score >= 9 -> Excellent ; 7 <= score < 9 -> Good ; < 7 -> Average
#    np.select checks the conditions in order and picks the matching label.
conditions = [
    df["score"] >= 9,
    (df["score"] >= 7) & (df["score"] < 9),
    df["score"] < 7,
]
labels = ["Excellent", "Good", "Average"]
df["score_category"] = np.select(conditions, labels, default="Average")   # default must be a string

# 2. Convert editors_choice: Y -> 1, N -> 0
df["editors_choice"] = df["editors_choice"].map({"Y": 1, "N": 0})

print("\nScore category counts:\n", df["score_category"].value_counts())
print("\nEditors choice counts:\n", df["editors_choice"].value_counts())

# ---------------- Part 2: NumPy Analysis ----------------
# 3. Yearly score growth = difference between consecutive yearly averages.
#    np.diff([a, b, c]) -> [b-a, c-b]  (one element fewer than the input)
yearly_growth = np.diff(avg_scores)
growth_years = years[1:]                  # growth for year[i] is year[i] - year[i-1]
print("\nYearly score growth (year: change):")
for y, g in zip(growth_years, yearly_growth):
    print(f"  {y}: {g:+.3f}")

# ---------------- Part 3 & 4: Visualizations (each saved) ----------------
# 4. Line graph: average score per release_year
plt.figure(figsize=(10, 5))
plt.plot(years, avg_scores, marker="o", color="tab:purple")
plt.title("Average Score Trend per Release Year")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(True, alpha=0.3)
save_graph("score_trend.png")

# 5. Stacked bar chart: count of score_category per release_year
#    groupby(...).size() counts rows; unstack() turns categories into columns;
#    fill_value=0 handles years where a category has no games.
cat_year = (
    df.groupby(["release_year", "score_category"]).size()
      .unstack(fill_value=0)
      [["Average", "Good", "Excellent"]]          # fixed stacking order
)
cat_year.plot(kind="bar", stacked=True, figsize=(13, 6),
              color=["tab:red", "tab:orange", "tab:green"])
plt.title("Score Category Count per Release Year")
plt.xlabel("Release Year")
plt.ylabel("Number of Games")
plt.legend(title="Score Category")
plt.xticks(rotation=60)
save_graph("score_category_stacked.png")

# 6. Histogram: distribution of score
plt.figure(figsize=(9, 5))
plt.hist(df["score"].to_numpy(), bins=20, color="tab:cyan", edgecolor="black")
plt.title("Distribution of Review Scores")
plt.xlabel("Score")
plt.ylabel("Frequency")
save_graph("score_distribution.png")

# ---------------- Part 5: Insights (computed from the data) ----------------
print("\n" + "-" * 70)
print("INSIGHTS")
print("-" * 70)

# (a) Years with the highest average scores
# NOTE: year 1970 has only ONE game (likely a data-entry error), so it is excluded
#       from the "best years" ranking to avoid a misleading result.
valid_years = df.groupby("release_year")["score"].agg(["mean", "count"])
top_years = valid_years[valid_years["count"] > 10]["mean"].sort_values(ascending=False).head(3)
print("\n(a) Years with highest average score:")
print(top_years.round(2))

# (b) Did high scores increase over time?
#     Compare the share of Excellent games in the first half vs second half of the years.
excellent_share = (cat_year["Excellent"] / cat_year.sum(axis=1)) * 100
mid = len(excellent_share) // 2
early, late = excellent_share.iloc[:mid].mean(), excellent_share.iloc[mid:].mean()
print(f"\n(b) Avg % of 'Excellent' games - earlier years: {early:.2f}% | later years: {late:.2f}%")
print("    -> High scores", "INCREASED" if late > early else "did NOT increase", "over time.")
print(f"    Largest single-year rise in avg score: {growth_years[yearly_growth.argmax()]} "
      f"({yearly_growth.max():+.2f})")

# (c) Does editors_choice correlate with high scores?
#     Average score of editor's-choice (1) vs normal (0) games, plus correlation coefficient.
print("\n(c) Average score by editors_choice (0 = No, 1 = Yes):")
print(df.groupby("editors_choice")["score"].mean().round(2))
corr = df["editors_choice"].corr(df["score"])
print(f"    Correlation (editors_choice vs score) = {corr:.3f}")
print("    -> Positive link: editor's choice games score clearly higher on average."
      if corr > 0.5 else "    -> Weak/moderate link.")

print(f"\nAll graphs saved in: {GRAPH_DIR}")
