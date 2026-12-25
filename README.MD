# DataCraft

**A Python-based data processing toolkit for dataset profiling, validation, cleaning, and reporting.**

DataCraft is a modular Python project designed to simplify common data preprocessing tasks. It allows users to load datasets, analyze their structure, validate data quality, clean inconsistent records, and export processed results with detailed reports.

## Features

- **Dataset Loading:** Load CSV and Excel files.
- **Data Profiling:** Generate dataset summaries, statistics, and missing-value information.
- **Data Validation:** Check required columns, data types, missing values, duplicate values, email formats, and numeric ranges.
- **Data Cleaning:** Trim whitespace, remove duplicate rows, and handle missing values using different strategies.
- **Data Export:** Export cleaned datasets to CSV and Excel.
- **JSON Reporting:** Generate structured reports in JSON format.
- **Logging:** Track application activities with rotating log files.
- **Configuration Management:** Customize project settings through a JSON configuration file.
- **Automated Testing:** Verify functionality using pytest.

## Project Structure

```text
DataCraft/
│
├── config/
│   └── settings.json
│
├── data/
│   └── samples/
│
├── logs/
│
├── output/
│
├── reports/
│
├── src/
│   └── datacraft/
│       └── core/
│           ├── loader.py
│           ├── profiler.py
│           ├── validator.py
│           ├── cleaner.py
│           ├── exporter.py
│           ├── reporter.py
│           ├── logger.py
│           └── config_manager.py
│
├── tests/
│
├── main.py
├── pyproject.toml
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Mahdiyar-vector/DataCraft.git
cd DataCraft
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the application:

```bash
python main.py
```

DataCraft will load the configured dataset, profile and validate it, perform cleaning operations, export the processed dataset, and generate a JSON report.

## Configuration

Project settings are stored in:

```text
config/settings.json
```

You can customize:

- Input and output file paths
- Logging level and log file path
- Data cleaning strategies
- Required columns and validation rules

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

## Technologies

- Python
- Pandas
- NumPy
- pytest
- JSON
- Python Logging

## Project Status

**Active Development**

DataCraft is currently being developed as a modular data processing toolkit, with an emphasis on code quality, maintainability, and automated testing.

## Author

**Mahdiyar**

GitHub: [Mahdiyar-vector](https://github.com/Mahdiyar-vector)