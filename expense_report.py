"""Create a monthly expense report and charts from a CSV file."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


REQUIRED_COLUMNS = {"date", "category", "amount", "note"}
OUTPUT_DIRECTORY = Path(__file__).resolve().parent / "outputs"


def load_expenses(csv_path: Path) -> tuple[pd.DataFrame, int]:
    """Load expenses, removing rows with missing, invalid, or negative amounts."""
    expenses = pd.read_csv(csv_path, encoding="utf-8-sig")
    missing_columns = REQUIRED_COLUMNS.difference(expenses.columns)
    if missing_columns:
        columns = ", ".join(sorted(missing_columns))
        raise ValueError(f"CSV is missing required column(s): {columns}.")

    expenses = expenses.copy()
    expenses["amount"] = pd.to_numeric(expenses["amount"], errors="coerce")
    valid_amounts = expenses["amount"].notna() & expenses["amount"].ge(0)
    skipped_rows = int((~valid_amounts).sum())
    expenses = expenses.loc[valid_amounts].copy()

    parsed_dates = pd.to_datetime(expenses["date"], errors="coerce")
    if parsed_dates.isna().any():
        invalid_count = int(parsed_dates.isna().sum())
        raise ValueError(
            f"CSV contains {invalid_count} row(s) with a missing or invalid date."
        )
    missing_categories = expenses["category"].isna() | expenses["category"].astype(
        str
    ).str.strip().eq("")
    if missing_categories.any():
        raise ValueError("CSV contains a row with a missing category.")

    expenses["date"] = parsed_dates
    expenses["category"] = expenses["category"].astype(str).str.strip()
    expenses["month"] = expenses["date"].dt.to_period("M")
    return expenses, skipped_rows


def create_category_chart(category_totals: pd.Series, output_path: Path) -> None:
    """Save a bar chart showing total spending for each category."""
    fig, axis = plt.subplots(figsize=(10, 6))
    if category_totals.empty:
        axis.text(0.5, 0.5, "No valid expenses to display", ha="center", va="center")
        axis.set_axis_off()
    else:
        category_totals = category_totals.sort_values(ascending=False)
        axis.bar(category_totals.index, category_totals.values, color="#2878B5")
        axis.set_title("Expenses by Category")
        axis.set_xlabel("Category")
        axis.set_ylabel("Amount ($)")
        axis.tick_params(axis="x", rotation=35)
        axis.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def create_monthly_chart(monthly_totals: pd.Series, output_path: Path) -> None:
    """Save a line chart showing total spending for each month."""
    fig, axis = plt.subplots(figsize=(10, 6))
    if monthly_totals.empty:
        axis.text(0.5, 0.5, "No valid expenses to display", ha="center", va="center")
        axis.set_axis_off()
    else:
        monthly_totals = monthly_totals.sort_index()
        month_labels = [month.strftime("%b %Y") for month in monthly_totals.index]
        axis.plot(
            month_labels,
            monthly_totals.values,
            marker="o",
            linewidth=2,
            color="#2A9D8F",
        )
        axis.set_title("Monthly Spending")
        axis.set_xlabel("Month")
        axis.set_ylabel("Amount ($)")
        axis.grid(True, linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def build_summary(expenses: pd.DataFrame, skipped_rows: int) -> str:
    """Return a readable text report containing totals and monthly top expenses."""
    lines = [
        "EXPENSE REPORT SUMMARY",
        "======================",
        f"Valid expense records: {len(expenses)}",
        f"Skipped rows (missing, invalid, or negative amount): {skipped_rows}",
        "",
        "TOTAL SPENDING BY MONTH",
        "-----------------------",
    ]

    if expenses.empty:
        lines.append("No valid expense records were found.")
    else:
        monthly_totals = expenses.groupby("month")["amount"].sum().sort_index()
        for month, total in monthly_totals.items():
            lines.append(f"{month.strftime('%B %Y')}: ${total:,.2f}")

        category_totals = expenses.groupby("category")["amount"].sum().sort_values(
            ascending=False
        )
        lines.extend(["", "TOTAL SPENDING BY CATEGORY", "---------------------------"])
        for category, total in category_totals.items():
            lines.append(f"{category}: ${total:,.2f}")

        lines.extend(["", "THREE LARGEST EXPENSES BY MONTH", "--------------------------------"])
        for month, month_expenses in expenses.groupby("month", sort=True):
            largest = month_expenses.sort_values(
                ["amount", "date"], ascending=[False, True], kind="mergesort"
            ).head(3)
            lines.append(f"{month.strftime('%B %Y')}:")
            for _, expense in largest.iterrows():
                note = str(expense["note"]) if pd.notna(expense["note"]) else ""
                lines.append(
                    f"  {expense['date'].strftime('%Y-%m-%d')} | "
                    f"{expense['category']} | ${expense['amount']:,.2f} | {note}"
                )

    return "\n".join(lines) + "\n"


def generate_report(csv_path: Path) -> tuple[Path, Path, Path, int]:
    """Process a CSV file and save the summary and both charts."""
    expenses, skipped_rows = load_expenses(csv_path)
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    category_totals = expenses.groupby("category")["amount"].sum()
    monthly_totals = expenses.groupby("month")["amount"].sum()
    category_chart = OUTPUT_DIRECTORY / "category_expenses.png"
    monthly_chart = OUTPUT_DIRECTORY / "monthly_spending.png"
    summary_path = OUTPUT_DIRECTORY / "expense_summary.txt"

    create_category_chart(category_totals, category_chart)
    create_monthly_chart(monthly_totals, monthly_chart)
    summary_path.write_text(build_summary(expenses, skipped_rows), encoding="utf-8")
    return category_chart, monthly_chart, summary_path, skipped_rows


def parse_arguments() -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(
        description="Summarize expenses from a CSV file and create charts."
    )
    parser.add_argument("csv_file", type=Path, help="Path to the input expense CSV file")
    return parser.parse_args()


def main() -> int:
    """Run the expense report command-line application."""
    args = parse_arguments()
    csv_path = args.csv_file
    if not csv_path.is_file():
        print(f"Error: input file not found: {csv_path}")
        return 1

    try:
        category_chart, monthly_chart, summary_path, skipped_rows = generate_report(
            csv_path
        )
    except (
        OSError,
        UnicodeDecodeError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
        ValueError,
    ) as error:
        print(f"Error: could not process '{csv_path}': {error}")
        return 1

    print("Expense report generated successfully.")
    print(f"Skipped rows: {skipped_rows}")
    print(f"Category chart: {category_chart}")
    print(f"Monthly chart: {monthly_chart}")
    print(f"Summary report: {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
