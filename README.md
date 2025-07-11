# Employee Productivity Engagement Analytics

This project analyzes employee engagement, productivity, sentiment, and clustering using dbt and Python.

## 📁 Project Structure

```
project_root/
│
├── models/
│   ├── staging/
│   ├── intermediate/
│   └── marts/
│
├── stretch_goal/
│   ├── employee_sentiment.py
│   └── employee_clustering.py
│
├── dbt_project.yml
├── README.md
└── ...
```

## ✅ Execution Order

Follow these steps **in order** to build all necessary models:

### 1. Run All Staging Models

These models load and prepare raw data for further transformation.

```bash
dbt run --select staging
```

### 2. Generate Sentiment Features via Python

This script creates a view called `int_employee_sentiment` using Python and sentiment analysis.

```bash
python stretch_goal/employee_sentiment.py
```

### 3. Run All Intermediate Models

This step creates derived features like attendance, survey aggregation, productivity, and sentiment scores.

```bash
dbt run --select intermediate
```

### 4. Perform Clustering via Python

This script enriches the `int_employee_clustering` model with cluster labels and PCA values.

```bash
python stretch_goal/employee_clustering.py
```

### 5. Run All Fact Models

These final models (`fct_`) build the tables used for reporting in Power BI and other tools.

```bash
dbt run --select marts
```
