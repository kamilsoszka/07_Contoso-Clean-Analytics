# Microsoft Fabric Contoso Sales Analytics

[![CI - Unit Tests](https://github.com/kamilsoszka/07_Contoso-Clean-Analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/kamilsoszka/07_Contoso-Clean-Analytics/actions/workflows/ci.yml)
[![Microsoft Fabric](https://img.shields.io/badge/Microsoft_Fabric-Direct_Lake-0078D4?logo=microsoftazure&logoColor=white)](https://fabric.microsoft.com/)
[![Apache Spark](https://img.shields.io/badge/Apache_Spark-PySpark_Delta-E25A1C?logo=apachespark&logoColor=white)](https://spark.apache.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-PBIR_&_TMDL-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Tests](https://img.shields.io/badge/Tests-Pytest_%26_Chispa-0A9EDC?logo=pytest&logoColor=white)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

End-to-end sales analytics and data-quality solution engineered with **Google Colab**, **OneDrive**, **Microsoft Fabric** (Dataflow Gen2, Data Pipeline, Lakehouse Delta tables, SQL analytics endpoint, PySpark), a **Direct Lake** semantic model (**TMDL**), governed **DAX** measures, **Power BI (PBIR)**, **Excel PivotTables**, and automated **GitHub Actions CI** unit testing.

---

## Project Overview

This project demonstrates a production-style analytics workflow for the Contoso retail dataset. Source CSV files are profiled and geographically cleansed in Google Colab, governed in OneDrive, ingested and orchestrated into a Microsoft Fabric Lakehouse, validated independently across four analytical engines (**Colab**, **SQL**, **DAX**, **PySpark**), modeled as a **Direct Lake** star schema in TMDL, and consumed simultaneously by Power BI and Excel.

Core engineering focus areas:
* Reproducible source profiling and geographic coordinate correction in Python/pandas.
* Governed OneDrive-to-Fabric ingestion via Dataflow Gen2 and automated Data Pipeline orchestration.
* Delta storage in `ContosoCleanLakehouse` (`dbo.*` schema) with SQL analytics endpoint & PySpark verification.
* Pure **Direct Lake** semantic modeling (`TMDL`) with centralized `_Measures` governance and role-playing date relationships.
* Cross-engine data-quality reconciliation across 4 independent engines.
* Automated **PySpark** unit testing (`pytest` + `chispa`) executed in **GitHub Actions CI**.
* Full Fabric Workspace version control via GitHub integration.

---

## Architecture

```mermaid
flowchart TD
    subgraph SourcePrep["1. Source Profiling & Data Quality"]
        CSV[("8 Contoso CSV Files<br/>5,890,897 rows")]
        Colab["Google Colab (Python / pandas)<br/>Schema, nulls, duplicates,<br/>geographic coordinate fixes"]
        OD["OneDrive<br/>Governed Curated CSVs"]
        CSV --> Colab --> OD
    end

    subgraph FabricIngest["2. Orchestration & Ingestion (Microsoft Fabric)"]
        Pipe["Refresh_Contoso_From_OneDrive<br/>Data Pipeline"]
        DF["Load_Contoso_From_OneDrive<br/>Dataflow Gen2"]
        Pipe -->|"1. RefreshDataflow"| DF
        OD --> DF
    end

    subgraph StorageValidation["3. Storage & Cross-Engine Validation"]
        LH[("ContosoCleanLakehouse<br/>6 Delta Tables (dbo.*)<br/>2,561,140 rows")]
        SQL["SQL Analytics Endpoint<br/>Relational Key & Row Audit"]
        NB["Contoso_Cross_Engine_Validation<br/>PySpark Notebook"]
        DF --> LH
        LH --> SQL
        LH --> NB
    end

    subgraph SemanticConsumption["4. Direct Lake Model & BI Consumption"]
        SM["Contoso Clean Sales Model<br/>Direct Lake (TMDL)<br/>20 Analytical DAX Measures"]
        Pipe -->|"2. PBISemanticModelRefresh"| SM
        LH -->|"DirectLake on OneLake"| SM
        SM --> PBI["Contoso Sales Performance<br/>Power BI Report (PBIR)"]
        SM --> XLS["Excel PivotTables<br/>Governed Measure Reuse"]
    end

    subgraph CICD["5. Source Control & CI"]
        Git["Fabric Git Integration<br/>Workspace <-> GitHub main"]
        CI["GitHub Actions CI<br/>pytest + chispa (src/ & tests/)"]
        CI -.-> Git
    end

    classDef storage fill:#0b2545,stroke:#134074,stroke-width:2px,color:#eef4f8;
    classDef compute fill:#134074,stroke:#8da9c4,stroke-width:2px,color:#ffffff;
    classDef bi fill:#003554,stroke:#0582ca,stroke-width:2px,color:#ffffff;
    classDef governance fill:#2d3142,stroke:#ef8354,stroke-width:2px,color:#ffffff;

    class CSV,OD,LH storage;
    class Colab,Pipe,DF,SQL,NB compute;
    class SM,PBI,XLS bi;
    class Git,CI governance;
```

---

## Microsoft Fabric Workspace Artifacts

The workspace (`07_Contoso-Clean-Analytics`) contains the following Git-tracked artifacts:

| Artifact | Type | Purpose |
|---|---|---|
| `Refresh_Contoso_From_OneDrive` | Data Pipeline | Orchestrates end-to-end refresh: Dataflow ingestion followed by Semantic Model refresh |
| `Load_Contoso_From_OneDrive` | Dataflow Gen2 | Ingests curated CSV files from OneDrive into Lakehouse Delta tables |
| `ContosoCleanLakehouse` | Lakehouse | Stores the 6 curated Delta tables under `dbo.*` |
| `ContosoCleanLakehouse` (SQL Endpoint) | SQL Analytics Endpoint | Relational SQL verification and exploration |
| `Contoso_Cross_Engine_Validation` | Notebook (PySpark) | Independent Spark-based table, row-count, null, and key uniqueness audit |
| `Contoso Clean Sales Model` | Semantic Model (TMDL) | Direct Lake star schema with `_Measures` and role-playing date relationships |
| `Contoso Sales Performance` | Power BI Report (PBIR) | Executive visual analytics built over governed model measures |

*(Note: Fabric automatically manages internal `StagingLakehouseForDataflows_*` and `StagingWarehouseForDataflows_*` artifacts for Dataflow Gen2 execution; these staging objects are excluded from Git version control.)*

---

## Source Data & Data Preparation (Google Colab)

The source layer contains **8 CSV files** totaling **5,890,897 rows**:
`currencyexchange.csv`, `customer.csv`, `date.csv`, `orderrows.csv`, `orders.csv`, `product.csv`, `sales.csv`, and `store.csv`.

Six curated analytical tables are loaded into Fabric (`currencyexchange`, `customer`, `date`, `product`, `sales`, `store`).

Before ingestion into OneDrive and Fabric, **Google Colab** executed reproducible profiling and remediation:
* Validated file availability, row/column counts, empty rows/columns, duplicate business keys, null keys, and infinite numerical values.
* Validated latitude and longitude boundaries and separated legitimate French overseas territories (**Guadeloupe**, **Martinique**, **Mayotte**, **La Réunion**) from actual geographic errors.
* Corrected **12 confirmed customer-coordinate mismatches**.
* Corrected **6 records** in `Saint-Pierre` and `Le Tampon` misclassified as `StateFull = Guyane` to `StateFull = La Réunion` while preserving `CountryFull = France`, city names, and coordinates.
* Preserved all **104,990** `customer.csv` rows cleanly in place without creating redundant production copies.

---

## Lakehouse & Cross-Engine Data Quality Validation

The curated data is independently reconciled across **four engines** (Colab, SQL, DAX, PySpark):

| Table (`ContosoCleanLakehouse`) | Columns | Verified Rows | Duplicate Keys | Null Keys | Status |
|---|---:|---:|---:|---:|---|
| `dbo.currencyexchange` | 4 | 100,450 | 0 | 0 | PASS |
| `dbo.customer` | 24 | 104,990 | 0 | 0 | PASS |
| `dbo.date` | 17 | 4,018 | 0 | 0 | PASS |
| `dbo.product` | 14 | 2,517 | 0 | 0 | PASS |
| `dbo.sales` | 13 | 2,349,091 | 0 | 0 | PASS |
| `dbo.store` | 11 | 74 | 0 | 0 | PASS |

* **SQL Analytics Endpoint:** Confirmed expected row counts, primary/composite key uniqueness, and zero null keys across all 6 tables.
* **DAX Query View:** Verified model-level row counts and key integrity across all 6 tables (`PASS`).
* **PySpark (`Contoso_Cross_Engine_Validation`):** Independently validated all **6 tables** totaling **2,561,140 rows** (`0` tables requiring review, final status: `PASS`).

---

## Automated Unit Testing & GitHub Actions CI

Core PySpark table validation logic is modularized in `src/validations.py` (`validate_table`) and verified automatically via **GitHub Actions** (`.github/workflows/ci.yml`) on every push to `main`:

* **CI Environment:** `ubuntu-latest`, Python **3.10**, Eclipse Temurin Java **17**.
* **Test Dependencies (`requirements.txt`):** `pyspark`, `delta-spark`, `pytest`, `chispa`, `pandas`, `pyarrow`, `requests`.
* **Test Suite (`tests/`):**
  * `tests/conftest.py`: Shared local `SparkSession` fixture.
  * `tests/test_validations.py`: Unit tests (`test_validate_table_success`, `test_validate_table_duplicates`) verifying row-count checks, null-key checks, and duplicate primary-key detection.

---

## Direct Lake Semantic Model (`Contoso Clean Sales Model`)

The semantic model is configured in **Direct Lake** mode over `ContosoCleanLakehouse` (`DirectLake - ContosoCleanLakehouse`) and defined in **TMDL**. It implements a star schema centered on `sales`:

### Relationships
* **Active (`m:1`):**
  * `sales[CustomerKey]` ➔ `customer[CustomerKey]`
  * `sales[ProductKey]` ➔ `product[ProductKey]`
  * `sales[StoreKey]` ➔ `store[StoreKey]`
  * `sales[OrderDate]` ➔ `date[Date]`
* **Inactive (`m:1`):**
  * `sales[DeliveryDate]` ➔ `date[Date]` (activated via `USERELATIONSHIP` for delivery-date metrics)

All relationships enforce single-direction filtering from dimension to fact. The `currencyexchange` table is present in the model and reserved for future multi-currency conversion logic.

![Semantic model star schema](docs/images/semantic-model-star-schema.png)

---

## Governed DAX Measures (`_Measures`)

All analytical KPIs reside in a dedicated `_Measures` table defined in TMDL (`definition/tables/_Measures.tmdl`), exposing **20 analytical measures** organized into display folders:

* **Base Measures:** `Sales Amount`, `Total Cost`, `Gross Margin`, `Gross Margin %`, `Total Quantity`, `Orders`, `Customers`, `Average Order Value`
* **Time Intelligence:** `Sales Amount MTD`, `Sales Amount QTD`, `Sales Amount YTD`, `Sales Amount PY`, `Sales YoY Change`, `Sales YoY %`
* **Cumulative & Ranking:** `Sales Running Total`, `Product Rank`, `Customer Rank`, `Store Rank`
* **Delivery-Date Analysis:** `Delivered Sales Amount`, `Delivered Orders`

The YoY calculations explicitly guard against periods with no current sales so future calendar dates return `BLANK()` instead of misleading `-100%` values.

![TMDL measures definition](docs/images/tmdl-measures-definition.png)

---

## DAX Query Validation & Excel Reuse

### DAX Query View Results
Direct execution against `Contoso Clean Sales Model` reconciled the following full-dataset totals:

| Metric | Validated Result |
|---|---:|
| Sales Amount | 2,298,959,215.01 |
| Total Cost | 1,013,993,459.63 |
| Gross Margin | 1,284,965,755.38 |
| Gross Margin % | 55.89% |
| Total Quantity | 7,384,887 |
| Orders | 980,666 |
| Customers | 86,908 |
| Average Order Value | 2,344.28 |

Time-intelligence validation covered **2016–2026**, reconciling cumulative running totals directly to total `Sales Amount`.

![DAX query measures validation](docs/images/dax-query-measures-validation.png)

### Excel PivotTable Consumption
The semantic model is connected directly to **Excel PivotTables**, confirming enterprise measure reuse outside Power BI. For **2025**, Excel reconciles to:
* **Sales Amount:** `299,946,187.10`
* **Sales Amount PY:** `325,037,485.20`
* **Sales YoY Change:** `-25,091,298.10`
* **Sales YoY %:** `-7.72%`

![Excel sales analysis for 2025](docs/images/excel-sales-analysis-2025.png)

---

## Power BI Reporting (`Contoso Sales Performance`)

The report is stored in **PBIR (Power BI Enhanced Report Format)** (`definition.pbir`, modular `pages/` and `visual.json` definitions, Fluent2/dark themes) and consumes the shared Direct Lake semantic model, delivering executive KPIs, monthly/YoY trend analysis, cumulative performance, and ranking views.

---

## Repository Structure

```text
07_Contoso-Clean-Analytics/
├── .github/
│   └── workflows/
│       └── ci.yml                              # GitHub Actions CI (Python 3.10, Java 17, pytest)
├── Contoso Clean Sales Model.SemanticModel/    # Direct Lake semantic model (TMDL)
│   └── definition/
│       ├── model.tmdl                          # Model settings & DirectLake reference
│       ├── relationships.tmdl                  # Star schema active/inactive relationships
│       └── tables/                             # 6 data tables + _Measures.tmdl
├── Contoso Sales Performance.Report/           # Power BI report in PBIR format
├── Contoso_Cross_Engine_Validation.Notebook/   # PySpark Lakehouse validation notebook
├── ContosoCleanLakehouse.Lakehouse/            # Lakehouse metadata & ALM settings
├── Load_Contoso_From_OneDrive.Dataflow/        # Dataflow Gen2 Power Query (mashup.pq)
├── Refresh_Contoso_From_OneDrive.DataPipeline/ # E2E Dataflow + Semantic Model orchestration
├── docs/
│   └── images/
│       ├── dax-query-measures-validation.png
│       ├── excel-sales-analysis-2025.png
│       ├── semantic-model-star-schema.png
│       └── tmdl-measures-definition.png
├── src/
│   ├── __init__.py
│   └── validations.py                          # Modular PySpark table validation logic
├── tests/
│   ├── __init__.py
│   ├── conftest.py                             # Local SparkSession test fixture
│   └── test_validations.py                     # Pytest unit tests for validate_table
├── CONTRIBUTING.md                             # Contribution guidelines
├── LICENSE                                     # MIT License
├── README.md                                   # Project documentation
├── requirements.txt                            # Python, PySpark, Delta & test dependencies
└── SECURITY.md                                 # Security policy
```

---

## How to Run Unit Tests Locally

```bash
git clone https://github.com/kamilsoszka/07_Contoso-Clean-Analytics.git
cd 07_Contoso-Clean-Analytics
pip install -r requirements.txt
pytest tests/ -v
```

---

## Technologies

* **Data Engineering & Storage:** Microsoft Fabric Lakehouse (Delta Lake), Dataflow Gen2, Data Pipeline, SQL Analytics Endpoint, PySpark, OneDrive, Google Colab (Python / pandas)
* **Modeling & BI:** Direct Lake Semantic Model, TMDL, DAX, Power BI (PBIR), Excel PivotTables
* **Testing & DevOps:** GitHub Actions CI, `pytest`, `chispa`, Fabric Git Integration

---

## License

This project is licensed under the [MIT License](LICENSE).
