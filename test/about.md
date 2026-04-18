# About ASER Lens

Tagline: Turn aggregate ASER data into a weekly DEO follow-up list.

ASER Lens is a decision-support prototype for District Education Officers. It helps them decide which district/division and grade segments need attention first for reading and arithmetic.

## Problem Statement

DEOs get aggregate ASER data, but it is hard to turn into action because the weak segments, the reading-arithmetic gap, and the year-over-year trend are not obvious at a glance. The consequence is delayed or misprioritized follow-up.

## Why This Solution Will Work

It works because it combines three things in one workflow:

- a cleaned one-table dataset,
- transparent ranking rules,
- and an interactive queue the DEO can use weekly.

This is not a black-box prediction system. It is a practical decision layer that turns ASER into a ranked worklist.

## DEO Workflow

1. Upload the ASER CSV or open the bundled sample.
2. Filter by state, year, grade, district/division, category, or indicator.
3. Review reading and arithmetic trends across years.
4. Inspect the grade gap and district heatmaps.
5. Open the priority queue to see what should be handled first.
6. Use the follow-up tracker to mark the next action.

## Prototype Behavior

The current Streamlit prototype already works interactively.

- CSV upload is live.
- Sidebar slicers update the visuals.
- Trend, heatmap, and priority views refresh from the selected filters.
- The priority queue is ranked with transparent rules.
- The follow-up tracker stores status changes in the current session.

## Data Flow

Raw ASER CSV -> standardize columns -> clean text and numeric fields -> derive performance bands and risk score -> output charts, ranked queue, and follow-up status.

## Data Design

The app is built around one clean fact table with these fields:

- year
- state
- district_division
- category
- indicator
- grade_age_group
- value_pct
- performance_band
- analysis_unit

Why this structure works:

- It matches the aggregate ASER source format.
- It supports Power BI slicers and trend visuals.
- It avoids unnecessary joins.

## Product Features

### 1. Risk Heatmap

Pain solved: a DEO cannot inspect every district-grade segment manually.

What it does: highlights low-performing combinations so weak areas stand out immediately.

### 2. Priority Action Queue

Pain solved: charts show patterns, but they do not tell the DEO what to do first.

What it does: ranks segments using reading level, arithmetic level, trend, gap, and weakest indicator.

### 3. Follow-up Tracker

Pain solved: follow-up visits are often discussed but not tracked clearly.

What it does: lets the user assign a session-based status such as visited, materials shared, or needs revisit.

## Why This Works Where Others Have Not

Most education dashboards stop at reporting. ASER Lens adds a transparent prioritization layer, so the DEO gets a ranked monthly queue instead of a static chart page. That means less interpretation work and faster decisions.

## Leading vs Lagging Data

Leading signals are the current reading and arithmetic percentages, the reading-arithmetic gap, and the weakest indicator in the latest year. These help choose action now.

Lagging signals are year-over-year change and improvement since the earliest year in view. These show whether the intervention worked.

## Strong Insights from the Sample Data

1. Lucknow Division Std III reading rises from 30.2 in 2022 to 41.1 in 2024, while arithmetic rises from 25.9 to 33.8. Reading improves faster, but arithmetic still trails by 7.3 points.
2. Lucknow Division Std V also improves, from 41.4 to 51.3 in reading and from 33.1 to 41.0 in arithmetic. The gap remains, which means numeracy still needs separate support.
3. Patna Division Std III rises from 24.1 to 34.0 in reading and from 18.3 to 24.2 in arithmetic. The base is low, so this segment stays high priority even after improvement.
4. Across the sample, arithmetic is consistently below reading by roughly 5 to 10 points. That is a practical signal to treat numeracy as its own intervention stream.
5. Every sample division improves from 2022 to 2024, but none reach a comfortable level. The trend is positive, but the work is not done.

## Power BI Requirements

The cleaned table supports multi-year trend reporting, slicers, and insight titles.

Recommended visuals:

- Trend line: reading vs arithmetic over time.
- Grade gap heatmap: where learning drops most by grade.
- District priority heatmap: which district-grade segments remain weak.
- Priority action queue: ranked follow-up list.
- Performance band split: critical vs needs attention vs adequate vs strong.

Recommended slicers:

- State
- Year
- Grade
- District/Division
- Category
- Indicator

## Practical AI Use

The project does not need a large AI system to be useful. The only practical AI-style use here is a small, explainable helper that can summarize the filtered dashboard or suggest a next action from the rule-based score.

## Limitations and How They Are Handled

- The data is aggregate, so the tool ranks district-grade segments, not individual schools.
- The follow-up tracker is session-based, so it proves the workflow but does not yet persist to a database.
- The sample file is small, so the real value appears when the full ASER extract is loaded.
- Label consistency matters, so the cleaning step standardizes district, grade, category, and indicator names before analysis.

## Success Metrics

- Weekly usage by DEOs.
- Time saved when choosing the next follow-up target.
- Share of high-priority segments that receive an action within the month.
- Improvement in reading and arithmetic for segments placed in the queue.

## Implementation Plan

### Pilot

- Start with one district or division.
- Load one cleaned ASER file.
- Review the priority queue with one DEO and one block team.
- Compare the ranked list with the actual field plan for the next month.

### Scale

- Add all districts in the state.
- Refresh the file when a new ASER release is available.
- Export the cleaned table to Power BI for broader reporting.

### Risks

- Data freshness: old files reduce trust.
- Adoption: if the ranking is not explainable, users will ignore it.
- Granularity: aggregate data cannot name weak schools yet.
- Data quality: inconsistent labels can distort comparisons unless cleaned carefully.

## Current Project Files

- [app.py](app.py)
- [README.md](README.md)
- [data/aser_sample.csv](data/aser_sample.csv)

## How to Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

Upload your own ASER CSV with the same schema, or use the bundled sample file.

## Bottom Line

ASER Lens is not a generic analytics dashboard. It is a practical DEO work tool that turns aggregate ASER data into a simple trend view, a ranked follow-up queue, and an explainable intervention workflow.