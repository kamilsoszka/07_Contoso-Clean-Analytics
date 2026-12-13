# Microsoft Fabric Contoso Sales Analytics

[![CI - Build](https://github.com/kamilsoszka/07_Contoso-Clean-Analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/kamilsoszka/07_Contoso-Clean-Analytics/actions/workflows/ci.yml)
[![Microsoft Fabric](https://img.shields.io/badge/Microsoft_Fabric-Direct_Lake-0078D4?logo=microsoftazure&logoColor=white)](https://fabric.microsoft.com/)
[![Apache Spark](https://img.shields.io/badge/Apache_Spark-PySpark_Delta-E25A1C?logo=apachespark&logoColor=white)](https://spark.apache.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-PBIR_&_TMDL-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Tests](https://img.shields.io/badge/Tests-Pytest_%26_Chispa-0A9EDC?logo=pytest&logoColor=white)](tests/)
[![Code Style: Ruff](https://img.shields.io/badge/Lint-Ruff-D7FF64?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## TL;DR

An end-to-end, production-style sales analytics and data-quality solution on **Microsoft Fabric**: Colab-based source profiling, governed OneDrive ingestion (Dataflow Gen2 + Data Pipeline), a Delta **Lakehouse**, a pure **Direct Lake** semantic model defined in **TMDL**, 20 governed **DAX** measures, a **PBIR** Power BI report, and Excel PivotTables reusing the same model.

All 6 curated tables (**2,561,140 rows**) are reconciled across **four independent engines**: Colab, SQL, DAX and PySpark.

**Recent hardening:** `main` is now a protected branch. Every change must arrive via Pull Request and pass a strict GitHub Actions `build` check (Ruff lint + format check, PySpark unit tests). Dependencies are pinned for deterministic builds, and bypassing the rules is disabled.

---

## Project Overview

Source CSV files are profiled and geographically cleansed in Google Colab, governed in OneDrive, ingested and orchestrated into a Fabric Lakehouse, validated across four analytical engines, modeled as a Direct Lake star schema in TMDL, and consumed simultaneously by Power BI and Excel.

Core engineering focus areas:

* Reproducible source profiling and geographic coordinate correction in Python/pandas.
* Governed OneDrive-to-Fabric ingestion via Dataflow Gen2 and Data Pipeline orchestration.
* Delta storage in `ContosoCleanLakehouse` (`dbo.*` schema) with SQL analytics endpoint and PySpark verification.
* Pure Direct Lake semantic modeling (TMDL) with centralized `_Measures` governance and role-playing date relationships.
* Cross-engine data-quality reconciliation (Colab, SQL, DAX, PySpark).
* Automated PySpark unit testing (`pytest` + `chispa`) gated by GitHub Actions CI.
* Full Fabric workspace version control via Git integration.

---

## Key Engineering Decisions

### Why Direct Lake

* **One copy of the data.** The semantic model reads Delta tables in OneLake directly. There is no second, imported copy to drift out of sync with the Lakehouse.
* **Refresh is a metadata operation.** The pipeline's `PBISemanticModelRefresh` step re-frames the model over the latest Delta version instead of re-importing millions of rows.
* **Import-class query performance without the import tax.** The 2.3M-row `sales` fact table is served from the VertiPaq engine without a scheduled full reload.
* **One governed model, many consumers.** Power BI and Excel PivotTables query the same `_Measures` layer, so KPI definitions live in exactly one place.
* **Trade-off accepted:** the model depends on well-formed Delta tables in the Lakehouse. That is why data quality is enforced upstream (Colab profiling) and verified downstream (cross-engine validation) rather than patched in DAX.

### Why Dependencies Are Pinned

* **Reproducibility.** Local development and CI resolve the same versions (for example PySpark `3.5.1` and Delta-Spark `3.2.0`), so a green build means the same thing everywhere.
* **PySpark and Delta-Spark are tightly coupled.** An unpinned minor bump can break Delta compatibility with no change in this repository. Pinning turns a surprise failure into a deliberate, reviewable upgrade PR.
* **Failures are attributable.** If CI goes red, the cause is a change in the diff, not upstream drift.

### Why Branch Protection Is Enforced

* **`main` is the source of truth** for the Fabric workspace Git integration. An unreviewed or failing commit there is a broken workspace.
* **A PR plus a passing `build` check is required to merge.** Tests and linting are an actual gate, not an optional signal.
* **No bypass, including for the repository owner.** Rules that admins can skip are not controls. A single-maintainer repository is exactly where discipline erodes first.
* **Result:** every change on `main` has a PR record, a CI result and a reviewable diff.

---

## CI/CD Pipeline

Workflow: `.github/workflows/ci.yml`, single job named `build`.

### Triggers and Concurrency

* Runs on **`push`** and **`pull_request`** targeting `main`.
* **Concurrency control** cancels in-progress runs for the same ref when a newer commit arrives, so no compute is wasted on superseded commits and the latest result is always the one that counts.

### Environment

* `ubuntu-latest`, Python **3.10**, Eclipse Temurin Java **17**.
* Dependencies installed from the pinned `requirements.txt`.

### Quality Gates (all must pass)

1. **Ruff lint:** enforces code-quality rules and PEP 8 conventions on `src/` and `tests/`.
2. **Ruff format check:** formatting is verified, not auto-fixed in CI.
3. **Pytest unit tests:** PySpark tests using a shared local `SparkSession` fixture and `chispa` for DataFrame assertions.

The Fabric notebook artifact (`Contoso_Cross_Engine_Validation.Notebook/`) is **explicitly excluded** from Ruff. It is a Fabric-managed artifact with platform-specific cell structure, not a Python package.

### PR Gates

| Rule | Setting |
|---|---|
| Direct pushes to `main` | Blocked |
| Pull Request required | Yes |
| Required status check | `build` must pass |
| Bypass of rules | Disabled |

### Test Suite

| File | Purpose |
|---|---|
| `tests/conftest.py` | Shared local `SparkSession` fixture |
| `tests/test_validations.py` | `test_validate_table_success`, `test_validate_table_duplicates`: row-count, null-key and duplicate primary-key detection for `validate_table` in `src/validations.py` |

### Run the Same Checks Locally

```bash
git clone https://github.com/kamilsoszka/07_Contoso-Clean-Analytics.git
cd 07_Contoso-Clean-Analytics
pip install -r requirements.txt
ruff check src tests
ruff format --check src tests
pytest tests/ -v
```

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

    subgraph CICD["5. Source Control & CI/CD"]
        PR["Pull Request -> main<br/>(branch protection)"]
        CI["GitHub Actions: build<br/>Ruff + pytest/chispa"]
        Git["Fabric Git Integration<br/>Workspace <-> GitHub main"]
        PR --> CI -->|"required check passes"| Git
    end

    classDef storage fill:#0b2545,stroke:#134074,stroke-width:2px,color:#eef4f8;
    classDef compute fill:#134074,stroke:#8da9c4,stroke-width:2px,color:#ffffff;
    classDef bi fill:#003554,stroke:#0582ca,stroke-width:2px,color:#ffffff;
    classDef governance fill:#2d3142,stroke:#ef8354,stroke-width:2px,color:#ffffff;

    class CSV,OD,LH storage;
    class Colab,Pipe,DF,SQL,NB compute;
    class SM,PBI,XLS bi;
    class PR,Git,CI governance;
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
| `Contoso_Cross_Engine_Validation` | Notebook (PySpark) | Independent Spark-based table, row-count, null and key-uniqueness audit |
| `Contoso Clean Sales Model` | Semantic Model (TMDL) | Direct Lake star schema with `_Measures` and role-playing date relationships |
| `Contoso Sales Performance` | Power BI Report (PBIR) | Executive visual analytics built over governed model measures |

*(Fabric automatically manages internal `StagingLakehouseForDataflows_*` and `StagingWarehouseForDataflows_*` artifacts for Dataflow Gen2 execution; these are excluded from Git version control.)*

---

## Source Data & Data Preparation (Google Colab)

The source layer contains **8 CSV files** totaling **5,890,897 rows**: `currencyexchange.csv`, `customer.csv`, `date.csv`, `orderrows.csv`, `orders.csv`, `product.csv`, `sales.csv`, `store.csv`.

Six curated analytical tables are loaded into Fabric: `currencyexchange`, `customer`, `date`, `product`, `sales`, `store`.

Before ingestion into OneDrive and Fabric, Google Colab executed reproducible profiling and remediation:

* Validated file availability, row/column counts, empty rows/columns, duplicate business keys, null keys and infinite numerical values.
* Validated latitude/longitude boundaries and separated legitimate French overseas territories (**Guadeloupe**, **Martinique**, **Mayotte**, **La R&eacute;union**) from actual geographic errors.
* Corrected **12 confirmed customer-coordinate mismatches**.
* Corrected **6 records** in `Saint-Pierre` and `Le Tampon` misclassified as `StateFull = Guyane` to `StateFull` = La R&eacute;union, preserving `CountryFull = France`, city names and coordinates.
* Preserved all **104,990** `customer.csv` rows in place, with no redundant production copies.

---

## Lakehouse & Cross-Engine Data Quality Validation

| Table (`ContosoCleanLakehouse`) | Columns | Verified Rows | Duplicate Keys | Null Keys | Status |
|---|---:|---:|---:|---:|---|
| `dbo.currencyexchange` | 4 | 100,450 | 0 | 0 | PASS |
| `dbo.customer` | 24 | 104,990 | 0 | 0 | PASS |
| `dbo.date` | 17 | 4,018 | 0 | 0 | PASS |
| `dbo.product` | 14 | 2,517 | 0 | 0 | PASS |
| `dbo.sales` | 13 | 2,349,091 | 0 | 0 | PASS |
| `dbo.store` | 11 | 74 | 0 | 0 | PASS |

* **SQL Analytics Endpoint:** confirmed expected row counts, primary/composite key uniqueness and zero null keys across all 6 tables.
* **DAX Query View:** verified model-level row counts and key integrity across all 6 tables (`PASS`).
* **PySpark (`Contoso_Cross_Engine_Validation`):** independently validated all 6 tables totaling **2,561,140 rows** (0 tables requiring review, final status `PASS`).

The same table-validation logic is modularized in `src/validations.py` (`validate_table`) and unit-tested in CI.

---

## Direct Lake Semantic Model (`Contoso Clean Sales Model`)

Configured in **Direct Lake** mode over `ContosoCleanLakehouse` and defined in **TMDL**. Star schema centered on `sales`:

### Relationships

* **Active (`m:1`):**
  * `sales[CustomerKey]` -> `customer[CustomerKey]`
  * `sales[ProductKey]` -> `product[ProductKey]`
  * `sales[StoreKey]` -> `store[StoreKey]`
  * `sales[OrderDate]` -> `date[Date]`
* **Inactive (`m:1`):**
  * `sales[DeliveryDate]` -> `date[Date]` (activated via `USERELATIONSHIP` for delivery-date metrics)

All relationships use single-direction filtering from dimension to fact. The `currencyexchange` table is present in the model and reserved for future multi-currency conversion logic.

![Semantic model star schema](docs/images/semantic-model-star-schema.png)

---

## Governed DAX Measures (`_Measures`)

All KPIs live in a dedicated `_Measures` table (`definition/tables/_Measures.tmdl`), exposing **20 measures** in display folders:

* **Base Measures:** `Sales Amount`, `Total Cost`, `Gross Margin`, `Gross Margin %`, `Total Quantity`, `Orders`, `Customers`, `Average Order Value`
* **Time Intelligence:** `Sales Amount MTD`, `Sales Amount QTD`, `Sales Amount YTD`, `Sales Amount PY`, `Sales YoY Change`, `Sales YoY %`
* **Cumulative & Ranking:** `Sales Running Total`, `Product Rank`, `Customer Rank`, `Store Rank`
* **Delivery-Date Analysis:** `Delivered Sales Amount`, `Delivered Orders`

YoY calculations explicitly guard against periods with no current sales, so future calendar dates return `BLANK()` instead of a misleading `-100%`.

![TMDL measures definition](docs/images/tmdl-measures-definition.png)

---

## DAX Query Validation & Excel Reuse

### DAX Query View Results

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

Time-intelligence validation covered **2016-2026**, reconciling cumulative running totals to total `Sales Amount`.

![DAX query measures validation](docs/images/dax-query-measures-validation.png)

### Excel PivotTable Consumption

The model connects directly to Excel PivotTables, confirming measure reuse outside Power BI. For **2025**:

* **Sales Amount:** `299,946,187.10`
* **Sales Amount PY:** `325,037,485.20`
* **Sales YoY Change:** `-25,091,298.10`
* **Sales YoY %:** `-7.72%`

![Excel sales analysis for 2025](docs/images/excel-sales-analysis-2025.png)

---

## Power BI Reporting (`Contoso Sales Performance`)

Stored in **PBIR** (`definition.pbir`, modular `pages/` and `visual.json` definitions, Fluent2/dark themes) and bound to the shared Direct Lake semantic model. Delivers executive KPIs, monthly and YoY trend analysis, cumulative performance and ranking views.

---

## Known Limitations

* **No automated Fabric deployment.** Git integration syncs the workspace, but there is no CI/CD-driven deployment (Service Principal, Fabric REST API, deployment pipelines) and no ALM promotion across dev/test/prod. Releases to the workspace are still a manual step.
* **Single environment.** One workspace, one Lakehouse. No environment-specific parameterization or rollback strategy beyond Git history.
* **Notebook code is not tested or linted.** `Contoso_Cross_Engine_Validation` is excluded from Ruff and pytest. Only the logic extracted into `src/validations.py` is covered; the notebook itself is verified by manual execution.
* **Narrow test coverage.** The suite covers `validate_table` (row count, null keys, duplicate keys) against a local SparkSession. There are no tests for DAX measures, TMDL structure, the PBIR report, Dataflow Gen2 transformations, or the Colab remediation logic.
* **CI does not touch Fabric.** Tests run on a local Spark/Delta runtime (Python 3.10, Java 17), not the Fabric Spark runtime, so runtime-specific behavior is not exercised.
* **Source preparation is manual.** Colab profiling and coordinate fixes are reproducible but not orchestrated or scheduled; they run outside the pipeline.
* **No data-quality gate in the pipeline.** Cross-engine validation is run on demand and is not a blocking step in `Refresh_Contoso_From_OneDrive`.
* **Git sync and branch protection interact.** Because `main` is protected, changes authored inside the Fabric workspace must be committed to a feature branch and merged via PR; direct workspace commits to `main` are rejected by design.
* **`currencyexchange` is unused.** The table is loaded and validated but no multi-currency measures exist yet.

---

## Repository Structure

```text
07_Contoso-Clean-Analytics/
|-- .github/
|   `-- workflows/
|       `-- ci.yml                              # GitHub Actions: Ruff + pytest (build)
|-- Contoso Clean Sales Model.SemanticModel/    # Direct Lake semantic model (TMDL)
|   `-- definition/
|       |-- model.tmdl                          # Model settings & DirectLake reference
|       |-- relationships.tmdl                  # Star schema active/inactive relationships
|       `-- tables/                             # 6 data tables + _Measures.tmdl
|-- Contoso Sales Performance.Report/           # Power BI report in PBIR format
|-- Contoso_Cross_Engine_Validation.Notebook/   # PySpark Lakehouse validation notebook (Ruff-excluded)
|-- ContosoCleanLakehouse.Lakehouse/            # Lakehouse metadata & ALM settings
|-- Load_Contoso_From_OneDrive.Dataflow/        # Dataflow Gen2 Power Query (mashup.pq)
|-- Refresh_Contoso_From_OneDrive.DataPipeline/ # E2E Dataflow + Semantic Model orchestration
|-- docs/
|   `-- images/
|-- src/
|   |-- __init__.py
|   `-- validations.py                          # Modular PySpark table validation logic
|-- tests/
|   |-- __init__.py
|   |-- conftest.py                             # Local SparkSession fixture
|   `-- test_validations.py                     # Pytest unit tests for validate_table
|-- CONTRIBUTING.md
|-- LICENSE
|-- README.md
|-- requirements.txt                            # Pinned Python, PySpark, Delta & test dependencies
`-- SECURITY.md
```

---

## Technologies

* **Data Engineering & Storage:** Microsoft Fabric Lakehouse (Delta Lake), Dataflow Gen2, Data Pipeline, SQL Analytics Endpoint, PySpark, OneDrive, Google Colab (Python / pandas)
* **Modeling & BI:** Direct Lake Semantic Model, TMDL, DAX, Power BI (PBIR), Excel PivotTables
* **Testing & DevOps:** GitHub Actions, GitHub branch protection, `ruff`, `pytest`, `chispa`, Fabric Git Integration

---

## License

This project is licensed under the [MIT License](LICENSE).
