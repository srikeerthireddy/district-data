# ASER Lens

ASER Lens is a decision-support prototype for District Education Officers (DEOs). It turns aggregate ASER tables into a ranked weekly follow-up list for reading and arithmetic.

## Product name

**ASER Lens**

## What the product does

It helps a DEO answer three practical questions:

- Which district/division and grade segments are still weak in reading or arithmetic?
- Where is improvement flat or negative across years?
- What should be followed up first this month?

Because the dataset is aggregate, the product ranks district-grade segments, not individual schools. If school-level data is added later, the same rules can be reused at that level.

## Why this solution will work

Most education dashboards stop at reporting. This one adds a transparent priority layer, so the DEO can see what is weak, why it is weak, and what should be handled first. That makes it easier to use in a weekly review meeting than a static chart page.

## Final cleaned dataset schema

Use one fact table.

### Fact_ASER_Aggregate

Recommended columns:

- `year` - integer survey year
- `state` - standardized state name
- `district_division` - standardized district or division name
- `category` - only `Reading` or `Arithmetic`
- `indicator` - normalized indicator label such as `Can Read Std II Text` or `Can Do Division`
- `grade_age_group` - normalized grade label such as `Std III`, `Std V`, `Std VIII`
- `value_pct` - numeric percentage
- `performance_band` - derived bucket: Critical, Needs attention, Adequate, Strong
- `analysis_unit` - derived text key: `State | District/Division | Grade | Category`

### Optional derived summary table

For Power BI or export, create a second table at district-grade level:

- `state`
- `district_division`
- `grade_age_group`
- `reading_pct`
- `arithmetic_pct`
- `composite_pct`
- `trend_pp`
- `risk_score`
- `priority_level`
- `weakest_indicator`

## Recommended transformations

- Standardize `District/Division` spelling and spacing
- Convert `Year` to whole numbers
- Standardize category values to `Reading` and `Arithmetic`
- Normalize indicators to consistent labels across years
- Normalize grade labels to `Std III`, `Std V`, `Std VIII`
- Convert `Value (%)` to numeric and clip to 0-100
- Remove duplicate rows for the same state, district, year, category, indicator, and grade
- Create `performance_band` from `value_pct`
- Create `analysis_unit` for dashboard labels and filtering
- Create a district-grade priority table by aggregating reading and arithmetic together

## Priority logic

The logic is transparent and rule-based.

### Inputs

- Current reading average
- Current arithmetic average
- Year-on-year change
- Gap between reading and arithmetic
- Weakest indicator in the latest year
- Whether improvement since the earliest year is flat

### Rules

- If composite performance is below 35, add 35 points
- If composite performance is 35 to 49.9, add 25 points
- If composite performance is 50 to 64.9, add 15 points
- If reading is below 40, add 20 points
- If arithmetic is below 40, add 20 points
- If the reading-arithmetic gap is greater than 15 points, add 10 points
- If year-on-year trend is zero or negative, add 15 points
- If total improvement from the earliest year in view is under 5 points, add 15 points
- If the weakest latest indicator is below 40, add 10 points

### Output

- `High` priority: score 65 or above
- `Medium` priority: score 40 to 64.9
- `Low` priority: score below 40

## Power BI report plan

Use 3 to 5 visuals with insight-led titles.

### 1. Trend line

**Insight title:** Reading has recovered faster than arithmetic, but both remain below comfortable levels in several districts

- Visual: line chart
- Axis: year
- Legend: category
- Value: average `value_pct`
- Purpose: show whether learning recovered after the 2022 dip

### 2. Grade gap heatmap

**Insight title:** Std III is still the weakest starting point in most district divisions

- Visual: matrix or heatmap
- Rows: grade
- Columns: category
- Values: average `value_pct`
- Purpose: show grade-level drop-offs

### 3. District priority heatmap

**Insight title:** These district-grade segments stay low even when the state average improves

- Visual: heatmap with district/division on rows and grade on columns
- Purpose: show where the DEO should focus visits and support first

### 4. Priority action queue

**Insight title:** Low reading plus low arithmetic and no improvement should go first

- Visual: bar chart or table sorted by `risk_score`
- Purpose: provide the ranked action list

### 5. Performance band split

**Insight title:** Most records are in the middle, but the critical tail still needs intervention

- Visual: stacked bar or donut chart
- Purpose: show how many observations are critical, needs attention, adequate, or strong

### Power BI slicers

- State
- Year
- Grade
- Optional: District/Division, Category, Indicator

### Suggested DAX measures

```DAX
Avg Value % = AVERAGE(Fact_ASER_Aggregate[value_pct])

Reading % =
CALCULATE(
    [Avg Value %],
    Fact_ASER_Aggregate[category] = "Reading"
)

Arithmetic % =
CALCULATE(
    [Avg Value %],
    Fact_ASER_Aggregate[category] = "Arithmetic"
)

YoY Change PP =
[Avg Value %]
    - CALCULATE(
        [Avg Value %],
        Fact_ASER_Aggregate[year] = MAX(Fact_ASER_Aggregate[year]) - 1
    )

Critical Segment Count =
CALCULATE(
    COUNTROWS(Fact_ASER_Aggregate),
    Fact_ASER_Aggregate[performance_band] = "Critical"
)
```

## Strong insights from the sample data

These are the kinds of statements the dashboard should surface once the real ASER file is loaded.

1. **Uttar Pradesh is recovering, but arithmetic still lags reading.** In Lucknow Division, Std III reading moves from 30.2 in 2022 to 41.1 in 2024, while arithmetic moves from 25.9 to 33.8. That is progress, but the arithmetic gap remains about 7 points.
2. **Bihar is improving from a lower base.** In Patna Division, Std III reading rises from 24.1 in 2022 to 34.0 in 2024, while arithmetic rises from 18.3 to 24.2. The district is moving in the right direction, but the gap is still large enough to need intervention.
3. **Std V is better than Std III, but still not strong enough.** In several district divisions, Std V is around 8 to 12 points above Std III, which shows progression with grade, but the absolute level is still below a comfortable threshold.
4. **The 2022 dip is visible in every district segment.** The sample starts in the high 20s and low 30s in 2022 and improves by 2024, but the recovery is partial, not complete. That means a DEO should not treat the trend as solved.
5. **Arithmetic remains the hardest area.** Across the sample, arithmetic values are usually 5 to 10 points below reading at the same grade and district. That is a clear signal to prioritize numeracy support, not just reading material.

## Product design

### Feature 1: Risk Heatmap

- Pain solved: a DEO cannot inspect every district-grade combination manually
- How it works: the app colors each district-grade segment based on average performance and trend
- Output: a fast visual map of weak areas

### Feature 2: Priority Action Queue

- Pain solved: charts do not tell the DEO what to do first
- How it works: a rule-based score ranks each district-grade segment by low current performance, weak improvement, and indicator weakness
- Output: a top-down follow-up list with a suggested action

### Feature 3: Follow-up Tracker

- Pain solved: follow-up visits often happen without a clear record
- How it works: the DEO or block officer marks a priority row as visited, materials shared, needs revisit, or closed in the current session
- Output: a simple status board for accountability

## Leading vs lagging data

- Leading signals: current reading and arithmetic percentages, the reading-arithmetic gap, and the weakest latest indicator
- Lagging signals: year-over-year change and improvement from the earliest year in view
- Why it matters: leading signals tell the DEO where to act now, lagging signals show whether the intervention is working

## AI use cases that stay practical

1. **Simple risk prediction**. Input: last two or three years of reading and arithmetic percentages for a district-grade segment. Output: a basic prediction of whether the segment will remain high risk next year. This can be done with logistic regression or a small decision tree.
2. **Action recommendation text**. Input: the current score components. Output: a short rule-based suggestion such as `send numeracy practice`, `schedule review visit`, or `monitor monthly`.
3. **Insight summary**. Input: the current filtered dashboard. Output: a short plain-language summary for the DEO describing what changed and what needs attention.

## Success metrics

- Weekly usage by DEOs
- Time to choose the next follow-up target, measured in minutes instead of manual spreadsheet review
- Share of high-priority segments that receive an action within the month
- Improvement in reading and arithmetic in the selected priority segments after intervention

## Implementation plan

### Pilot: one district

- Load one district/division's aggregate ASER data
- Validate the cleaned schema
- Test the priority ranking with one DEO and one block team
- Compare the queue against the intervention plan for the next month

### Scale: state level

- Add all district divisions
- Refresh the file when a new ASER release is available
- Add role-based views for DEO, block officer, and analyst
- Export the queue into PDF or Excel for offline review

### Limitations

- Aggregate data cannot identify individual weak schools yet
- The follow-up tracker in the current prototype is session-based, not persisted to a database
- Old or inconsistent labels will distort comparisons unless cleaning stays strict

### Risks

- Data freshness: the file is only useful if it is updated on time
- Adoption: if the score cannot be explained, the DEO will not trust it
- Granularity: because the source is aggregate, the product cannot yet name individual weak schools
- Data quality: inconsistent district labels or grade labels will break comparisons unless cleaned carefully

## How to run

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Run the app:

```bash
streamlit run app.py
```

3. Upload your ASER CSV or use the bundled sample in `data/aser_sample.csv`.

## Notes

- The bundled sample uses the same columns as your screenshot.
- The app is intentionally built around aggregate data so it can work immediately with the file you already have.
