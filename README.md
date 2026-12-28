
# E-Commerce Data Engineering Pipeline

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache-Airflow-017CEE?logo=apacheairflow&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-16%20passed-brightgreen)

## Project Overview

I developed this project to apply and strengthen my skills in
data engineering using the Brazilian Olist e-commerce dataset.

The pipeline processes nine CSV files, cleans and validates
the data, and loads it into PostgreSQL. The data is then
organized into a star schema for analytical purposes.

I used Apache Airflow to orchestrate the workflow and Docker
Compose to manage the development environment.

## Key Results

| Metric | Result |
|---|---:|
| Raw datasets | 9 |
| Raw records | 1,550,922 |
| Processed records | 1,289,091 |
| Duplicate geolocation records removed | 261,831 |
| Staging tables | 9 |
| Dimension tables | 4 |
| Fact table records | 112,650 |
| Automated unit tests passed | 16/16 |
| Airflow tasks completed | 4/4 |
| Observed pipeline execution time | 4 min 16 sec |

## Architecture

```mermaid
flowchart TD
    A["Olist E-Commerce Dataset"] --> B["Raw CSV Files"]
    B --> C["Data Extraction"]
    C --> D["Data Transformation"]
    D --> E["Data Quality Validation"]
    E --> F["Processed Data"]
    F --> G["PostgreSQL Staging"]
    G --> H["Dimensional Data Warehouse"]
    H --> I["Source-to-Target Validation"]
    I --> J["Data Ready for Analysis"]

    K["Apache Airflow"] -.-> C
    K -.-> D
    K -.-> E
    K -.-> G
    K -.-> H
    K -.-> I
```

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python and Pandas | Data extraction and transformation |
| PostgreSQL | Staging and dimensional data warehouse |
| SQLAlchemy | Database connectivity and loading |
| SQL | Data modeling and validation |
| Apache Airflow | Workflow orchestration |
| Docker Compose | Container management |
| pytest | Automated testing |

## Dataset

This project uses the
[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

It contains nine related datasets covering customers, orders,
products, sellers, payments, reviews, geolocation, order items
and product category translations.

The data covers the period from September 2016 to October 2018.

The original CSV files are excluded from this repository.

## Project Structure

| Directory or File | Description |
|-------------------|-------------|
| `src/extract.py` | CSV extraction and input file checks |
| `src/transform.py` | Data cleaning and transformation |
| `src/validate.py` | Data integrity validation |
| `src/load.py` | PostgreSQL connection and data loading |
| `dags/` | Airflow workflow |
| `sql/` | Database schemas, warehouse population and validation |
| `tests/` | Automated unit tests |
| `data/raw/` | Original CSV files |
| `data/processed/` | Transformed datasets |
| `docs/images/` | Execution screenshots |
| `Dockerfile` | Airflow image configuration |
| `docker-compose.yml` | PostgreSQL and Airflow services |
| `.env.example` | Environment configuration template |
| `requirements.txt` | Python dependencies |

## ETL Pipeline

| Stage | Description |
|-------|-------------|
| Extraction | Read and verify nine CSV files using Pandas. |
| Transformation | Remove duplicates, handle missing values and standardize data types. |
| Validation | Check primary keys, foreign keys and referential integrity. |
| Loading | Load validated data into PostgreSQL staging tables using SQLAlchemy. |

## Data Warehouse

The analytical warehouse follows a star schema with four
dimension tables and one fact table.

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FACT_SALES : customer
    DIM_PRODUCTS ||--o{ FACT_SALES : product
    DIM_SELLERS ||--o{ FACT_SALES : seller
    DIM_DATE ||--o{ FACT_SALES : date

    DIM_CUSTOMERS {
        bigint customer_key PK
        varchar customer_id UK
        varchar customer_unique_id
        text city
        varchar state
    }

    DIM_PRODUCTS {
        bigint product_key PK
        varchar product_id UK
        text category_name
        text category_name_english
    }

    DIM_SELLERS {
        bigint seller_key PK
        varchar seller_id UK
        text city
        varchar state
    }

    DIM_DATE {
        integer date_key PK
        date full_date
        integer year
        integer quarter
        integer month
    }

    FACT_SALES {
        bigint sales_key PK
        varchar order_id
        integer order_item_id
        bigint customer_key FK
        bigint product_key FK
        bigint seller_key FK
        integer date_key FK
        text order_status
        numeric price
        numeric freight_value
        numeric total_value
    }
```

Each record in `fact_sales` represents one order item.

The combination of `order_id` and `order_item_id` uniquely
identifies each item within an order.

### Warehouse Results

| Table | Rows |
|---|---:|
| dim_customers | 99,441 |
| dim_products | 32,951 |
| dim_sellers | 3,095 |
| dim_date | 774 |
| fact_sales | 112,650 |

## Challenges and Design Decisions

- Removed 261,831 duplicate geolocation records.
- Standardized ZIP code prefixes to preserve leading zeros.
- Designed the fact table at the order-item level.

## Data Quality and Reconciliation

After building the warehouse, I compared the staging data
with the final fact table to verify that the loading process
preserved the expected records and monetary amounts.

| Validation | Result |
|---|---|
| Source and target row counts | PASS |
| Product price reconciliation | PASS |
| Freight amount reconciliation | PASS |
| Calculated total values | PASS |
| Duplicate business keys | PASS |

### Monetary Results

| Metric | Amount (BRL) |
|---|---:|
| Product prices | 13,591,643.70 |
| Freight costs | 2,251,909.54 |
| Combined amount | 15,843,553.24 |

These amounts include all loaded order items, regardless
of their order status.

![Warehouse Validation](docs/images/warehouse-validation.png)

## Workflow Orchestration

Apache Airflow manages the execution of four dependent tasks.

```mermaid
flowchart TD
    A["Extract, Transform and Validate"]
    B["Load Staging Tables"]
    C["Build Data Warehouse"]
    D["Validate Data Warehouse"]

    A --> B --> C --> D
```

The DAG is triggered manually and includes automatic retries,
task-level logging and validation checks.

The final task compares row counts, product prices and
freight amounts between staging and the warehouse.

If a validation fails, the task raises an exception.

### Airflow Execution

All four tasks completed successfully in an observed
execution time of 4 minutes and 16 seconds.

![Airflow Execution](docs/images/airflow-success.png)

## Automated Testing

I used pytest to verify the extraction, transformation
and validation modules.

The tests use synthetic datasets and temporary files to
check both expected behavior and error handling.

| Test Module | Passed |
|---|---:|
| Extraction | 4 |
| Transformation | 5 |
| Data integrity | 7 |
| Total | 16 |

![Pytest Results](docs/images/pytest-results.png)

## Installation and Execution

### Prerequisites

- Git
- Python
- Docker Desktop or Docker Engine with Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/Mariam12633/ecommerce-data-engineering.git
```

```bash
cd ecommerce-data-engineering
```

### 2. Configure environment variables

Create a `.env` file using `.env.example` as a template
and configure the PostgreSQL credentials.

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On Linux or macOS:

```bash
cp .env.example .env
```

Update the credentials before starting the containers.

### 3. Download the dataset

Download the original CSV files from
[Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Create the `data/raw/` directory and place all nine CSV files
from the Olist dataset inside it, keeping their original filenames.

### 4. Start the Docker containers

```bash
docker compose up -d --build
```

Check the running services:

```bash
docker compose ps
```

### 5. Run the ETL pipeline

Once Airflow is ready, open the web interface:

[http://localhost:8080](http://localhost:8080)

Sign in using the locally generated Airflow credentials.

Activate and trigger the DAG from the web interface or
run the following commands:

```bash
docker compose exec airflow airflow dags unpause ecommerce_etl_pipeline
```

```bash
docker compose exec airflow airflow dags trigger ecommerce_etl_pipeline
```

Monitor the task execution through the Airflow interface.

### 6. Run unit tests

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux and macOS:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the tests:

```bash
python -m pytest
```

### 7. Stop the services

```bash
docker compose down
```

The PostgreSQL data is preserved through a named Docker volume.

## Explore the Data Warehouse

Once the pipeline has completed, the following SQL queries
can be used to explore the warehouse.

### Check the number of order items

```sql
SELECT COUNT(*) AS total_order_items
FROM warehouse.fact_sales;
```

### Verify monetary totals

```sql
SELECT
    SUM(price) AS total_price,
    SUM(freight_value) AS total_freight,
    SUM(total_value) AS combined_amount
FROM warehouse.fact_sales;
```

### Analyze monthly order activity

```sql
SELECT
    d.year,
    d.month,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.price) AS total_product_value
FROM warehouse.fact_sales f
JOIN warehouse.dim_date d
    ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;
```


## Author

**Mariam Cheddadi**

Data Engineering | Business Intelligence | DevOps

GitHub: [Mariam12633](https://github.com/Mariam12633)
