# Python-Based ETL Pipeline: DummyJSON API to SQL Server

A modular Python ETL project that extracts sample data from the DummyJSON REST API, transforms and validates it with Pandas, and loads the resulting datasets into Microsoft SQL Server.

## Project Overview

This project demonstrates how to build an end-to-end ETL workflow with Python. It retrieves products, users, and carts data from an external API, prepares the data for analytical use, and stores the transformed datasets in SQL Server.

The code is organized into separate extraction, transformation, and loading modules to make each stage easier to understand, test, and maintain.

## Architecture

```mermaid
flowchart LR
    A[DummyJSON REST API] --> B[Extract - Requests]
    B --> C[Transform - Pandas]
    C --> D[Data Quality Checks]
    D --> E[Load - SQLAlchemy and PyODBC]
    E --> F[(Microsoft SQL Server)]
```

## Data Sources

The pipeline uses these DummyJSON endpoints:

- `https://dummyjson.com/products`
- `https://dummyjson.com/users`
- `https://dummyjson.com/carts`

The extraction module requests the available records from each endpoint and validates the API response before converting the returned data into Pandas DataFrames.

## ETL Workflow

### 1. Extract

- Sends HTTP GET requests using the `requests` library.
- Uses a request timeout and checks HTTP response status codes.
- Validates that the API response has the expected structure.
- Logs successful extraction and extraction errors.

### 2. Transform

Uses Pandas to prepare four datasets:

| Output dataset | Description |
|---|---|
| `product_dim` | Product attributes prepared for analysis. |
| `customers_dim` | Customer attributes, including selected address fields. |
| `orders_fact` | Cart-level order information and discount calculations. |
| `order_items_fact` | One row per item in an order, including quantity and item-level amounts. |

The transformation stage includes data quality checks such as required-value checks, duplicate-key checks, valid numeric ranges, positive item quantities, and discount calculations. The pipeline also checks that order records reference existing customers and that order items reference existing orders and products before loading.

### 3. Load

- Connects to Microsoft SQL Server through SQLAlchemy and the `pyodbc` driver.
- Reads database connection settings from environment variables loaded from a local `.env` file.
- Loads the four output datasets using a **Full Refresh** strategy.

The current implementation uses `if_exists="replace"`. Each run replaces the target table with the newly transformed dataset rather than appending another copy of the same sample records.

## Technology Stack

- **Python 3.13**
- **Requests** - HTTP requests to the REST API
- **Pandas** - data transformation and validation
- **SQLAlchemy** - database connection and SQL interface
- **PyODBC** - ODBC connectivity to SQL Server
- **Microsoft SQL Server** - target database
- **python-dotenv** - local environment configuration
- **Logging** - console and file-based execution logs
- **Git** - source code version control

Exact Python package versions are listed in [`requirements.txt`](requirements.txt).

## Project Structure

```text
project_1/
├── README.md
├── requirements.txt
├── .gitignore
├── .env                  # Local configuration; do not commit
├── logs/                 # Created automatically; do not commit
└── scripts/
    ├── pipeline.py       # Main ETL workflow
    └── etl/
        ├── extract.py    # API extraction and response validation
        ├── transform.py  # Data transformations and quality checks
        └── load.py       # SQL Server loading
```

## Setup and Run

These instructions assume Windows, PowerShell, Python 3.13, and a locally accessible SQL Server instance.

### 1. Clone the repository

```powershell
git clone https://github.com/mostafaalakwar/dummyjson-etl-pipeline.git
cd dummyjson-etl-pipeline
```

### 2. Create and activate a virtual environment

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install the dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Prepare SQL Server and the ODBC driver

Before running the pipeline:

- Make sure SQL Server is installed and running.
- Install **ODBC Driver 18 for SQL Server**.
- Create the target database in SQL Server. The pipeline creates/replaces its output tables, but it does not create the database itself.

### 5. Configure the database connection

Create a local file named `.env` in the repository root. Add your own SQL Server settings:

```dotenv
DB_DRIVER=ODBC Driver 18 for SQL Server
DB_SERVER=YOUR_SERVER_NAME\YOUR_INSTANCE
DB_NAME=YOUR_DATABASE_NAME
DB_TRUSTED_CONNECTION=yes
DB_TRUST_SERVER_CERTIFICATE=yes
```

Replace the example server, instance, and database values with your own settings. Do not commit the real `.env` file or publish private connection details. The `.gitignore` file excludes `.env` from Git.

### 6. Run the pipeline

From the repository root, run:

```powershell
python .\scripts\pipeline.py
```

The pipeline runs the Extract, Transform, and Load stages in sequence. Execution messages are displayed in the terminal and written to `logs/pipeline.log`.

## Logging and Error Handling

The project uses Python's `logging` module to record execution progress and errors. Logs are written to both:

- The PowerShell console.
- `logs/pipeline.log`.

The extraction stage handles request-related errors and invalid API response structures. The loading stage records database-loading exceptions and re-raises them so that a failed load is not silently treated as successful.

## Loading Strategy and Current Scope

This project currently uses **Full Refresh** loading. The target tables are replaced each time the pipeline runs. This is appropriate for the current sample API exercise, where the source data is static demonstration data and repeated extraction does not represent a new incremental batch.

The current implementation relies on Pandas `to_sql` to create or replace the output tables. Explicit SQL DDL, primary-key and foreign-key constraints, incremental loading, and automated orchestration are not part of the current implementation.

## Possible Future Improvements

- Define explicit SQL Server table schemas and database constraints.
- Add automated unit tests for transformation and validation logic.
- Add incremental loading when using a source that supports meaningful change tracking.
- Add workflow orchestration with Apache Airflow.
- Add CI checks for code quality and automated tests.

## Notes

This project uses the DummyJSON API as a demonstration data source. It is intended as a learning and portfolio project for practicing Python-based ETL development; it is not presented as a production-grade data platform.
