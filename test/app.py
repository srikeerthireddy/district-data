from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st


APP_TITLE = "ASER Lens"
DEFAULT_DATA_PATH = Path(__file__).parent / "data" / "DATASET.xlsx - District_data (1).csv"



st.set_page_config(page_title=APP_TITLE, page_icon="📚", layout="wide")
st.title(APP_TITLE)
st.caption("Decision support for District Education Officers using ASER aggregate learning data.")


CANONICAL_COLUMNS = {
    "year": "year",
    "state": "state",
    "district/division": "district_division",
    "district_division": "district_division",
    "district": "district_division",
    "district / division": "district_division",
    "school_id": "school_id",
    "school name": "school_name",
    "school_name": "school_name",
    "category": "category",
    "indicator": "indicator",
    "indicator_name": "indicator",
    "grade/age group": "grade_age_group",
    "grade_age_group": "grade_age_group",
    "grade": "grade_age_group",
    "grade/age": "grade_age_group",
    "value (%)": "value_pct",
    "value (%) ": "value_pct",
    "value_pct": "value_pct",
    "value": "value_pct",
}

GRADE_NORMALIZATION = {
    "iii": "Std III",
    "3": "Std III",
    "std 3": "Std III",
    "std iii": "Std III",
    "v": "Std V",
    "5": "Std V",
    "std 5": "Std V",
    "std v": "Std V",
    "viii": "Std VIII",
    "8": "Std VIII",
    "std 8": "Std VIII",
    "std viii": "Std VIII",
}

CATEGORY_NORMALIZATION = {
    "reading": "Reading",
    "read": "Reading",
    "arithmetic": "Arithmetic",
    "math": "Arithmetic",
    "numeracy": "Arithmetic",
}

INDICATOR_NORMALIZATION = {}
FOLLOW_UP_STATUS_OPTIONS = [
    "Not started",
    "Visited",
    "Materials shared",
    "Needs revisit",
    "Closed",
]


@st.cache_data
def load_data(source: Any | None = None) -> pd.DataFrame:
    if source is None:
        df = pd.read_csv(DEFAULT_DATA_PATH)
    elif isinstance(source, (bytes, bytearray)):
        df = pd.read_csv(io.BytesIO(source))
    else:
        df = pd.read_csv(source)
    df = standardize_columns(df)
    df = clean_data(df)
    return df


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    renamed = {}
    for column in df.columns:
        key = str(column).strip().lower()
        renamed[column] = CANONICAL_COLUMNS.get(key, key.replace(" ", "_"))
    return df.rename(columns=renamed)


def normalize_text(value: Any) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def normalize_grade(value: Any) -> str:
    text = normalize_text(value).lower().replace(".", "").replace("-", " ")
    return GRADE_NORMALIZATION.get(text, normalize_text(value))


def normalize_category(value: Any) -> str:
    text = normalize_text(value).lower()
    return CATEGORY_NORMALIZATION.get(text, normalize_text(value).title())


def normalize_indicator(value: Any) -> str:
    text = normalize_text(value).lower()
    return INDICATOR_NORMALIZATION.get(text, normalize_text(value))


def normalize_district(value: Any) -> str:
    return normalize_text(value)


def safe_mean(values: pd.Series) -> float | None:
    if values.empty:
        return None
    mean_value = values.mean()
    if pd.isna(mean_value):
        return None
    return float(mean_value)


def performance_band(value: float) -> str:
    if value < 40:
        return "Critical"
    if value < 60:
        return "Needs attention"
    if value < 75:
        return "Adequate"
    return "Strong"


def priority_from_score(score: float) -> str:
    if score >= 65:
        return "High"
    if score >= 40:
        return "Medium"
    return "Low"


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    required_columns = {
        "year",
        "state",
        "district_division",
        "category",
        "indicator",
        "grade_age_group",
        "value_pct",
    }
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    cleaned = df.copy()
    cleaned["year"] = pd.to_numeric(cleaned["year"], errors="coerce").astype("Int64")
    cleaned["state"] = cleaned["state"].apply(normalize_text)
    cleaned["district_division"] = cleaned["district_division"].apply(normalize_district)
    cleaned["category"] = cleaned["category"].apply(normalize_category)
    cleaned["indicator"] = cleaned["indicator"].apply(normalize_indicator)
    cleaned["grade_age_group"] = cleaned["grade_age_group"].apply(normalize_grade)
    cleaned["value_pct"] = pd.to_numeric(cleaned["value_pct"], errors="coerce")
    cleaned = cleaned.dropna(subset=["year", "value_pct"])
    cleaned["value_pct"] = cleaned["value_pct"].clip(lower=0, upper=100)
    cleaned["performance_band"] = cleaned["value_pct"].apply(performance_band)
    cleaned["analysis_unit"] = (
        cleaned["state"]
        + " | "
        + cleaned["district_division"]
        + " | "
        + cleaned["grade_age_group"]
        + " | "
        + cleaned["category"]
    )
    return cleaned


@st.cache_data
def build_priority_table(filtered: pd.DataFrame) -> pd.DataFrame:
    if filtered.empty:
        return pd.DataFrame(
            columns=[
                "analysis_unit",
                "district_division",
                "state",
                "grade_age_group",
                "indicator",
                "reading_pct",
                "arithmetic_pct",
                "trend_pp",
                "risk_score",
                "priority_level",
                "action",
            ]
        )

    rows = []
    for (state, district_division, grade_age_group), group in filtered.groupby(
        ["state", "district_division", "grade_age_group"], dropna=False
    ):
        latest_year = int(group["year"].max())
        latest = group[group["year"] == latest_year]
        prev = group[group["year"] == latest_year - 1]

        reading_latest = safe_mean(latest.loc[latest["category"] == "Reading", "value_pct"])
        arithmetic_latest = safe_mean(latest.loc[latest["category"] == "Arithmetic", "value_pct"])
        reading_prev = safe_mean(prev.loc[prev["category"] == "Reading", "value_pct"])
        arithmetic_prev = safe_mean(prev.loc[prev["category"] == "Arithmetic", "value_pct"])
        weakest_indicator = latest.sort_values("value_pct", ascending=True).iloc[0]["indicator"] if not latest.empty else ""
        weakest_indicator_value = float(latest.sort_values("value_pct", ascending=True).iloc[0]["value_pct"]) if not latest.empty else 0.0

        current_values = [v for v in [reading_latest, arithmetic_latest] if v is not None]
        previous_values = [v for v in [reading_prev, arithmetic_prev] if v is not None]
        current_composite = float(sum(current_values) / len(current_values)) if current_values else 0.0
        previous_composite = float(sum(previous_values) / len(previous_values)) if previous_values else current_composite
        trend_pp = current_composite - previous_composite

        score = 0.0
        if current_composite < 35:
            score += 35
        elif current_composite < 50:
            score += 25
        elif current_composite < 65:
            score += 15
        else:
            score += 5

        if reading_latest is not None and reading_latest < 40:
            score += 20
        if arithmetic_latest is not None and arithmetic_latest < 40:
            score += 20
        if reading_latest is not None and arithmetic_latest is not None and abs(reading_latest - arithmetic_latest) > 15:
            score += 10
        if trend_pp <= 0:
            score += 15
        elif trend_pp < 5:
            score += 8

        earliest_year = int(group["year"].min())
        earliest = group[group["year"] == earliest_year]
        reading_earliest = safe_mean(earliest.loc[earliest["category"] == "Reading", "value_pct"])
        arithmetic_earliest = safe_mean(earliest.loc[earliest["category"] == "Arithmetic", "value_pct"])
        earliest_values = [v for v in [reading_earliest, arithmetic_earliest] if v is not None]
        earliest_composite = float(sum(earliest_values) / len(earliest_values)) if earliest_values else current_composite
        if current_composite - earliest_composite < 5:
            score += 15

        if reading_latest is not None and arithmetic_latest is not None and min(reading_latest, arithmetic_latest) < 45:
            score += 5

        if weakest_indicator and weakest_indicator_value < 40:
            score += 10

        risk_score = min(100.0, score)
        priority_level = priority_from_score(risk_score)
        if priority_level == "High":
            action = "Schedule block visit and assign remedial support"
        elif priority_level == "Medium":
            action = "Monitor monthly and deploy targeted practice material"
        else:
            action = "Maintain and track quarterly"

        rows.append(
            {
                "analysis_unit": f"{state} | {district_division} | {grade_age_group}",
                "district_division": district_division,
                "state": state,
                "grade_age_group": grade_age_group,
                "indicator": weakest_indicator,
                "reading_pct": round(float(reading_latest), 1) if reading_latest is not None else None,
                "arithmetic_pct": round(float(arithmetic_latest), 1) if arithmetic_latest is not None else None,
                "trend_pp": round(float(trend_pp), 1),
                "risk_score": round(float(risk_score), 1),
                "priority_level": priority_level,
                "action": action,
            }
        )

    return pd.DataFrame(rows).sort_values(["risk_score", "analysis_unit"], ascending=[False, True])


@st.cache_data
def monthly_overview(filtered: pd.DataFrame) -> pd.DataFrame:
    if filtered.empty:
        return pd.DataFrame(columns=["year", "category", "value_pct"])
    return (
        filtered.groupby(["year", "category"], as_index=False)["value_pct"]
        .mean()
        .sort_values(["year", "category"])
    )


@st.cache_data
def grade_overview(filtered: pd.DataFrame) -> pd.DataFrame:
    if filtered.empty:
        return pd.DataFrame(columns=["grade_age_group", "category", "value_pct"])
    return (
        filtered.groupby(["grade_age_group", "category"], as_index=False)["value_pct"]
        .mean()
        .sort_values(["grade_age_group", "category"])
    )


@st.cache_data
def district_band_summary(filtered: pd.DataFrame) -> pd.DataFrame:
    if filtered.empty:
        return pd.DataFrame(columns=["district_division", "grade_age_group", "value_pct"])
    return (
        filtered.groupby(["district_division", "grade_age_group"], as_index=False)["value_pct"]
        .mean()
        .sort_values(["district_division", "grade_age_group"])
    )


def metric_text(df: pd.DataFrame, category: str) -> str:
    if df.empty:
        return "-"
    values = df.loc[df["category"] == category, "value_pct"]
    if values.empty or pd.isna(values.mean()):
        return "-"
    return f"{values.mean():.1f}%"


uploaded = st.file_uploader("Upload ASER CSV", type=["csv"])
try:
    data = load_data(uploaded.getvalue() if uploaded is not None else None)
except Exception as exc:  # noqa: BLE001
    st.error(f"Could not load data: {exc}")
    st.stop()


with st.sidebar:
    st.header("Filters")
    state_options = sorted(data["state"].dropna().unique().tolist())
    year_options = sorted(int(year) for year in data["year"].dropna().unique())
    grade_options = sorted(data["grade_age_group"].dropna().unique().tolist())
    category_options = sorted(data["category"].dropna().unique().tolist())
    district_options = sorted(data["district_division"].dropna().unique().tolist())
    indicator_options = sorted(data["indicator"].dropna().unique().tolist())

    selected_states = st.multiselect("State", state_options, default=state_options)
    selected_years = st.multiselect("Year", year_options, default=year_options)
    selected_grades = st.multiselect("Grade", grade_options, default=grade_options)
    selected_categories = st.multiselect("Category", category_options, default=category_options)
    selected_districts = st.multiselect("District/Division", district_options, default=district_options)
    selected_indicators = st.multiselect("Indicator", indicator_options, default=indicator_options)

    st.divider()
    st.write("Priority rules")
    st.caption("High priority = low current learning + weak improvement over time + low category/indicator score.")


filtered = data[
    data["state"].isin(selected_states)
    & data["year"].isin(selected_years)
    & data["grade_age_group"].isin(selected_grades)
    & data["category"].isin(selected_categories)
    & data["district_division"].isin(selected_districts)
    & data["indicator"].isin(selected_indicators)
].copy()

if "follow_up_status" not in st.session_state:
    st.session_state.follow_up_status = {}

summary = filtered.groupby("category", as_index=False)["value_pct"].mean() if not filtered.empty else pd.DataFrame(columns=["category", "value_pct"])
priority_table = build_priority_table(filtered)
trend = monthly_overview(filtered)
grade_df = grade_overview(filtered)
district_heat = district_band_summary(filtered)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Records in view", f"{len(filtered):,}")
col2.metric("District/Division units", f"{filtered['district_division'].nunique():,}" if not filtered.empty else "0")
col3.metric("Reading average", metric_text(summary, "Reading"))
col4.metric("Arithmetic average", metric_text(summary, "Arithmetic"))

st.markdown("### Reading and arithmetic trend")
st.caption("Insight title: Track whether reading is recovering faster than arithmetic across the selected years.")
if trend.empty:
    st.info("Choose filters that return at least one record.")
else:
    fig_trend = px.line(
        trend,
        x="year",
        y="value_pct",
        color="category",
        markers=True,
        title="Reading recovery is outpacing arithmetic only where intervention is already targeted",
        labels={"year": "Year", "value_pct": "Average value (%)", "category": "Category"},
    )
    fig_trend.update_layout(legend_title_text="")
    st.plotly_chart(fig_trend, width="stretch")

left, right = st.columns(2)
with left:
    st.markdown("### Grade gap heatmap")
    st.caption("Insight title: Spot where higher grades or one category are trailing behind.")
    if grade_df.empty:
        st.info("No grade-level data for the current filters.")
    else:
        grade_pivot = grade_df.pivot(index="grade_age_group", columns="category", values="value_pct").fillna(0)
        fig_heat = px.imshow(
            grade_pivot,
            text_auto=".1f",
            aspect="auto",
            color_continuous_scale="RdYlGn",
            title="Where learning drops most by grade",
            labels=dict(x="Category", y="Grade", color="Average value (%)"),
        )
        st.plotly_chart(fig_heat, width="stretch")

with right:
    st.markdown("### Priority risk heatmap")
    st.caption("Insight title: Flag the district/grade segments that need immediate field follow-up.")
    if district_heat.empty:
        st.info("No district-level data for the current filters.")
    else:
        district_pivot = district_heat.pivot(index="district_division", columns="grade_age_group", values="value_pct").fillna(0)
        fig_school = px.imshow(
            district_pivot,
            text_auto=".1f",
            aspect="auto",
            color_continuous_scale="RdYlGn",
            title="District segments that stay low even after repeated years of measurement",
            labels=dict(x="Grade", y="District/Division", color="Average value (%)"),
        )
        st.plotly_chart(fig_school, width="stretch")

st.markdown("### Priority action queue")
st.caption("Transparent rule-based ranking. No black-box scoring. Each row shows why a district-grade-indicator cell is high, medium, or low priority.")
if priority_table.empty:
    st.info("No priority rows for the current filters.")
else:
    display_cols = [
        "analysis_unit",
        "district_division",
        "state",
        "grade_age_group",
        "indicator",
        "reading_pct",
        "arithmetic_pct",
        "trend_pp",
        "risk_score",
        "priority_level",
        "action",
    ]
    st.dataframe(
        priority_table[display_cols],
        width="stretch",
        hide_index=True,
    )

st.markdown("### Follow-up tracker")
st.caption("Working interaction: choose a priority row, assign a follow-up status, and keep the status in this session.")
if priority_table.empty:
    st.info("Select filters that return at least one priority row.")
else:
    tracker_options = priority_table["analysis_unit"].tolist()
    selected_unit = st.selectbox("Priority row", tracker_options)
    saved_status = st.session_state.follow_up_status.get(selected_unit, "Not started")
    status_index = FOLLOW_UP_STATUS_OPTIONS.index(saved_status) if saved_status in FOLLOW_UP_STATUS_OPTIONS else 0
    selected_status = st.selectbox("Status", FOLLOW_UP_STATUS_OPTIONS, index=status_index)
    note = st.text_input("Note", placeholder="e.g. revisit in 2 weeks")
    save_col, _ = st.columns([1, 4])
    with save_col:
        if st.button("Save follow-up status"):
            st.session_state.follow_up_status[selected_unit] = selected_status
            st.success(f"Saved {selected_status} for {selected_unit}")

    tracked_table = priority_table.copy()
    tracked_table["follow_up_status"] = tracked_table["analysis_unit"].map(
        lambda unit: st.session_state.follow_up_status.get(unit, "Not started")
    )
    if note:
        st.caption(f"Latest note: {note}")
    st.dataframe(
        tracked_table[["analysis_unit", "risk_score", "priority_level", "follow_up_status", "action"]],
        width="stretch",
        hide_index=True,
    )

st.markdown("### What this data model means")
st.write(
    "This prototype uses one clean fact table: each row is a state-year-district-category-indicator-grade observation. "
    "That shape matches the data in your screenshot and works well for Power BI because the same row can feed trend charts, "
    "risk ranking, and district summaries without duplicate joins."
)
