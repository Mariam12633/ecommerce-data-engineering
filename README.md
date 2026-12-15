
# E-Commerce Data Engineering Pipeline

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-017CEE?logo=apacheairflow&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-16%20passed-brightgreen)

## Project Overview

An end-to-end data engineering project that implements an
automated ETL pipeline and a dimensional data warehouse
using real-world Brazilian e-commerce data.

The project covers the complete data lifecycle, from raw
CSV ingestion to analytical data modeling, including data
cleaning, integrity validation, PostgreSQL integration,
workflow orchestration, and automated unit testing.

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
    F --> G["PostgreSQL - Staging"]
    G --> H["Dimensional Data Warehouse"]
    H --> I["Source-to-Target Validation"]
    I --> J["Analytics and BI"]

    K["Apache Airflow"] -.-> C
    K -.-> D
    K -.-> E
    K -.-> G
    K -.-> H
    K -.-> I
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development and automation |
| Pandas | Data processing and transformation |
| SQL | Data modeling and analytical queries |
| PostgreSQL | Relational database and data warehouse |
| SQLAlchemy | Database connectivity |
| Docker | Containerized infrastructure |
| Docker Compose | Multi-container management |
| Apache Airflow | Workflow orchestration and monitoring |
| pytest | Automated unit testing |
| Git | Version control |

## Dataset

The project uses the Brazilian E-Commerce Public Dataset
by Olist, available on Kaggle.

Dataset:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The dataset contains information about:

- Customers
- Orders
- Order items
- Payments
- Reviews
- Products
- Sellers
- Geolocation
- Product category translations

The data covers the period from September 2016
to October 2018.

## Project Structure

```text
ecommerce-data-engineering/
├── dags/
│   └── ecommerce_etl_dag.py
├── data/
│   ├── raw/
│   └── processed/
├── docs/
│   └── images/
├── sql/
│   ├── init_schemas.sql
│   ├── validate_load.sql
│   ├── create_warehouse.sql
│   ├── populate_warehouse.sql
│   └── validate_warehouse.sql
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── validate.py
│   └── load.py
├── tests/
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_validate.py
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── pytest.ini
├── requirements.txt
└── README.md
```

## ETL Pipeline

### 1. Extraction

- Automated CSV ingestion.
- Required input file validation.
- Dataset profiling and logging.
- Explicit error handling for missing files.

### 2. Transformation

- Duplicate record removal.
- Postal code standardization.
- Date and timestamp conversion.
- Column name normalization.
- Missing category handling.
- Data type conversion.
- Processed dataset generation.

### 3. Data Quality Validation

- Primary key uniqueness checks.
- Composite primary key validation.
- Null key detection.
- Foreign key integrity checks.
- Detection of orphan records.

### 4. Loading

- PostgreSQL connection using SQLAlchemy.
- Environment-based database configuration.
- Transactional loading.
- Batch insertion using chunks.
- Automated staging table creation.
- Full-refresh loading strategy.

## Data Warehouse

The analytical data warehouse follows a dimensional
Star Schema design.

### Dimensional Model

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

The grain of the fact table is one order item,
uniquely identified by order_id and order_item_id.

The model implements surrogate keys, primary and
foreign key constraints, indexes, generated columns,
and monetary values with fixed decimal precision.

### Warehouse Results

| Table | Rows |
|---|---:|
| dim_customers | 99,441 |
| dim_products | 32,951 |
| dim_sellers | 3,095 |
| dim_date | 774 |
| fact_sales | 112,650 |

## Data Quality and Reconciliation

Source-to-target reconciliation was performed to
validate the consistency of the dimensional model.

| Validation | Result |
|---|---|
| Source and target row counts | PASS |
| Monetary amount reconciliation | PASS |
| Calculated total values | PASS |
| Duplicate business keys | PASS |

| Monetary metric | Amount (BRL) |
|---|---:|
| Product prices | 13,591,643.70 |
| Freight costs | 2,251,909.54 |
| Combined amount | 15,843,553.24 |

These amounts include all loaded order items,
regardless of order status.

![Warehouse Validation](docs/images/warehouse-validation.png)

## Workflow Orchestration

Apache Airflow orchestrates the pipeline through
four dependent tasks.

```mermaid
flowchart LR
    A["Extract, Transform & Validate"]
    B["Load Staging"]
    C["Build Warehouse"]
    D["Validate Warehouse"]

    A --> B --> C --> D
```

The DAG includes:

- Task dependencies.
- Automatic retries.
- Execution monitoring.
- Task-level logging.
- Automated reconciliation checks.
- Failure propagation through exceptions.

### Successful DAG Execution

All four tasks completed successfully in an observed
execution time of 4 minutes and 16 seconds.

![Airflow Execution](docs/images/airflow-success.png)

## Automated Testing

The project includes 16 automated unit tests using pytest.

| Test Module | Passed |
|---|---:|
| Extraction | 4 |
| Transformation | 5 |
| Data integrity | 7 |
| Total | 16 |

The tests validate normal behavior and error handling
using synthetic datasets and temporary files.

![Pytest Results](docs/images/pytest-results.png)

## Installation and Usage

### Prerequisites

- Git
- Python
- Docker Desktop or Docker Engine with Docker Compose

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-data-engineering.git

cd ecommerce-data-engineering
```

### 2. Configure Environment Variables

Create a `.env` file using `.env.example` as a template
and configure the PostgreSQL credentials.

Never commit the `.env` file to version control.

### 3. Download the Dataset

Download the nine CSV files from the Olist Kaggle
dataset and place them in:

```text
data/raw/
```

The original dataset is not included in the repository.

### 4. Start the Infrastructure

```bash
docker compose up -d --build
```

Verify the containers:

```bash
docker compose ps
```

### 5. Access Apache Airflow

Open:

http://localhost:8080

Retrieve the locally generated Airflow credentials
and sign in.

Activate and trigger the DAG:

```bash
docker compose exec airflow airflow dags unpause ecommerce_etl_pipeline

docker compose exec airflow airflow dags trigger ecommerce_etl_pipeline
```

Monitor the execution through the Airflow interface.

### 6. Run Unit Tests

Create a Python virtual environment and install the
project dependencies.

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies and run the tests:

```bash
pip install -r requirements.txt
python -m pytest
```

### 7. Stop the Infrastructure

```bash
docker compose down
```

The named Docker volumes preserve the database data.

## Engineering Practices

- Modular Python architecture.
- Separation of extraction, transformation,
  validation, and loading responsibilities.
- Environment-based configuration.
- Containerized development environment.
- Transactional database operations.
- Dimensional data modeling.
- Automated workflow orchestration.
- Data quality controls.
- Automated unit testing.
- Version control.

## Limitations and Future Improvements

This project is designed as a local development
and data engineering portfolio project.

Potential improvements include:

- Incremental loading and upsert strategies.
- Apache Parquet for intermediate data storage.
- Production-ready Airflow deployment.
- PostgreSQL integration tests.
- CI/CD with GitHub Actions.
- Cloud deployment and object storage.
- Extended models for payments and customer reviews.
- Power BI dashboards and analytical reporting.

## Author

Mariam

Data Engineering | Business Intelligence | DevOps