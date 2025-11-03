
# 🏏 IPL Data Pipeline Project

### 📘 Overview

This project demonstrates a complete **end-to-end data pipeline** built around the **IPL (Indian Premier League) dataset** from Kaggle.
It covers everything from raw data ingestion to automated transformation, orchestration, and visualization — using modern data engineering tools.

---

### ⚙️ Tech Stack

- **Database:** PostgreSQL
- **Transformation:** dbt (Data Build Tool)
- **Orchestration:** Dagster
- **Visualization:** Streamlit
- **Language:** SQL, Python
- **IDE:** VS Code

---

### 🗂️ Project Workflow

#### 1. Data Ingestion

- IPL dataset imported from **Kaggle**.
- Loaded into **PostgreSQL** with three schemas:
  - `raw` → holds original unprocessed data.
  - `staging` → intermediate layer for cleaning and transformation.
  - `analytics` → final, ready-to-use cleaned tables.

#### 2. Data Transformation (dbt)

- A **dbt project** was initialized and connected to the PostgreSQL database.
- SQL models were written to clean and standardize the data inside the `staging` schema.
- dbt automatically built and materialized the cleaned tables in the `analytics` schema.
- This ensures version-controlled, modular, and reproducible data transformations.

#### 3. Workflow Automation (Dagster)

- **Dagster** was used for orchestration.
- It automates the process of running dbt models, ensuring that raw → staging → analytics flow happens seamlessly.
- Each pipeline run is tracked, logged, and monitored for reliability.

#### 4. Visualization (Streamlit)

- The cleaned `analytics` tables were visualized using **Streamlit**.
- Interactive and visually appealing dashboards were created to analyze IPL trends — such as player stats, team performance, and match insights.

---

### 🔄 Pipeline Flow Summary

Kaggle Dataset → PostgreSQL (raw) → dbt (staging) → dbt (analytics) → Dagster → Streamlit Dashboard

---



### 📊 Key Features

- Fully automated **ETL pipeline**.
- **Schema-based data management** for clear data lineage.
- Modular SQL transformations using **dbt**.
- Automated orchestration with **Dagster**.
- Interactive **Streamlit dashboards** for easy insights.
