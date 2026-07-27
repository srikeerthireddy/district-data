# 📊 ASER Lens

ASER Lens is a decision-support dashboard designed for **District Education Officers (DEOs)** to identify weak learning outcomes using ASER (Annual Status of Education Report) aggregate data. Instead of only displaying statistics, the system prioritizes districts and grade segments that require immediate educational intervention through a transparent, rule-based risk scoring model.

---

## 🚀 Problem Statement

Educational dashboards often provide descriptive analytics but do not help decision-makers determine **where to act first**.

ASER Lens bridges this gap by transforming aggregate ASER datasets into a prioritized action list that helps DEOs answer:

- Which districts and grades have the weakest learning outcomes?
- Where has improvement stagnated across multiple years?
- Which district-grade combinations require immediate intervention?

---

## ✨ Features

- 📈 Learning trend analysis across multiple years
- 📚 Reading vs Arithmetic performance comparison
- 🔥 District-wise priority heatmap
- 🎯 Rule-based Risk Score generation
- 📋 Priority Action Queue for decision making
- 📊 Performance band classification
- 🔍 Interactive filtering by State, Year, Grade, Category, and District
- 📄 Export-ready dashboard insights

---

## 🛠 Tech Stack

| Category | Technology |
|----------|------------|
| Dashboard | Power BI |
| Data Cleaning | Power Query |
| Data Analysis | DAX |
| Data Source | ASER Dataset |
| Visualization | Charts, Heatmaps, Matrix, KPI Cards |

---

## 📂 Dataset

The dashboard uses cleaned ASER aggregate data containing:

- Year
- State
- District / Division
- Grade
- Reading Indicators
- Arithmetic Indicators
- Learning Percentage
- Performance Bands
- Risk Scores

---

## 📐 Data Model

### Fact Table

```
Fact_ASER_Aggregate
```

Contains

- Year
- State
- District
- Category
- Indicator
- Grade
- Value (%)
- Performance Band
- Analysis Unit

---

## 📊 Dashboard Pages

### 📈 Learning Trend

Shows year-wise improvement in Reading and Arithmetic performance.

---

### 🔥 District Priority Heatmap

Visualizes district-grade combinations requiring immediate intervention.

---

### 🎯 Priority Action Queue

Ranks districts based on a transparent risk scoring algorithm.

---

### 📚 Grade Comparison

Compares Reading and Arithmetic performance across grades.

---

### 📊 Performance Distribution

Displays the percentage of observations classified as:

- Critical
- Needs Attention
- Adequate
- Strong

---

## ⚙ Risk Scoring Logic

The dashboard generates a priority score using multiple educational indicators.

| Condition | Score |
|------------|-------|
| Composite < 35 | +35 |
| Composite 35–50 | +25 |
| Reading < 40 | +20 |
| Arithmetic < 40 | +20 |
| Reading-Arithmetic Gap > 15 | +10 |
| No Year-over-Year Improvement | +15 |
| Total Improvement < 5 | +15 |
| Weakest Indicator < 40 | +10 |

### Priority Levels

- 🔴 High Priority
- 🟠 Medium Priority
- 🟢 Low Priority

---

## 📈 Key Insights

The dashboard helps identify:

- Weak district-grade combinations
- Reading vs Arithmetic learning gaps
- Long-term learning trends
- High-risk educational regions
- Priority intervention targets

---

## 💡 Business Impact

ASER Lens enables education administrators to:

- Reduce manual analysis time
- Prioritize intervention efforts
- Monitor district performance
- Improve resource allocation
- Track educational recovery over time

---

## 🚀 Future Improvements

- Machine Learning based risk prediction
- AI-generated intervention recommendations
- School-level analysis
- Automated report generation
- Live data integration
- Role-based dashboard access

---

## 📸 Dashboard Preview

<img width="1917" height="1018" alt="Screenshot 2026-07-27 125043" src="https://github.com/user-attachments/assets/34583bad-33ef-444b-abff-8d16b4a39aea" />

<img width="1917" height="1016" alt="Screenshot 2026-07-27 125054" src="https://github.com/user-attachments/assets/ac0bc346-682c-40be-b32f-c76370c1cc2d" />



```
Dashboard Overview
Trend Analysis
District Heatmap
Priority Queue
```

---

## 👨‍💻 Author

**Y. Sri Keerthi**

- LinkedIn: https://linkedin.com/in/sri-keerthi-y
- GitHub: https://github.com/srikeerthireddy

---
