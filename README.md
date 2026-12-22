# Expense Report Automation with Charts

A beginner-friendly Python project that reads expense records from a CSV file,
checks the amounts, summarizes spending, and creates two visual reports. The
included sample data is fictional and covers January through March 2025.

## Features

- Reads expense data with **Pandas**.
- Skips rows with missing, non-numeric, or negative amounts and reports how
  many rows were skipped.
- Calculates monthly totals and category totals.
- Lists the three largest expenses in each month.
- Creates a category spending bar chart and a monthly spending line chart with
  **Matplotlib**.
- Writes all generated files to the `outputs/` directory, replacing previous
  results each run.
- Uses fixed input data and report formatting for consistent results when run
  repeatedly.
- Shows friendly messages for missing files, malformed CSV files, and invalid
  report data.

## Project structure

```text
Expense-Report-Automation/
├── expense_report.py
├── sample_expenses.csv
├── requirements.txt
├── README.md
└── outputs/
    ├── category_expenses.png
    ├── monthly_spending.png
    └── expense_summary.txt
```

The `outputs/` folder and its files are created automatically when the program
runs.

## Requirements and installation

- Python 3.9 or newer
- pip

From the project directory, install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the included sample data with this exact command from the project directory:

```bash
python expense_report.py sample_expenses.csv
```

To process another CSV, pass its path as the positional command-line argument:

```bash
python expense_report.py path/to/your_expenses.csv
```

The script prints the skipped-row count and the locations of the generated
files. A missing input file, unreadable CSV, missing required column, or invalid
date/category produces an error message and a non-zero exit status.

## CSV format

The input CSV must have these columns:

| Column | Description | Example |
| --- | --- | --- |
| `date` | Expense date in a format Pandas can parse | `2025-01-03` |
| `category` | Expense category | `Transportation` |
| `amount` | Non-negative numeric amount | `28.50` |
| `note` | Short description of the expense | `Metro pass reload` |

Rows with a blank, non-numeric, or negative `amount` are skipped. The sample
file includes 48 valid fictional expenses and two invalid-amount examples so
that this behavior can be observed. Dates and categories are required for
otherwise valid records.

## Generated files

- `outputs/category_expenses.png` — bar chart of total spending by category.
- `outputs/monthly_spending.png` — line chart of total spending by month.
- `outputs/expense_summary.txt` — valid/skipped row counts, monthly totals,
  category totals, and up to three largest expenses per month.

The summary report is plain text and can be opened in any text editor. Charts
are saved as PNG images and can be viewed with an image viewer.

## Sample output

Running the included sample file reports 48 valid records and two skipped
amounts. The monthly totals include:

```text
Valid expense records: 48
Skipped rows (missing, invalid, or negative amount): 2

TOTAL SPENDING BY MONTH
January 2025: $588.48
February 2025: $602.79
March 2025: $552.44
```

The report also lists all category totals and the three largest expenses under
each month. Both chart images are regenerated alongside the text report.
