"""Tools that let the agent analyse an uploaded CSV without running arbitrary code."""
from typing import Literal

from langchain.tools import tool

Stat = Literal["mean", "sum", "count", "median", "min", "max"]


def make_data_tools(df, charts):
    def group(group_by, value, stat):
        for col in (group_by, value):
            if col not in df.columns:
                raise ValueError(f"No column '{col}'. Columns: {list(df.columns)}")
        return df.groupby(group_by)[value].agg(stat)

    @tool
    def describe_data() -> str:
        """Show the uploaded CSV's size, column types, missing values and summary statistics."""
        return (f"Rows: {len(df)}\nTypes:\n{df.dtypes.to_string()}\n"
                f"Missing:\n{df.isna().sum().to_string()}\n"
                f"Summary:\n{df.describe(include='all').to_string()}")

    @tool
    def group_stats(group_by: str, value: str, stat: Stat) -> str:
        """Calculate a statistic of the value column for each group in the uploaded CSV."""
        try:
            return group(group_by, value, stat).head(50).to_string()
        except (ValueError, TypeError) as e:
            return f"Error: {e}"

    @tool
    def bar_chart(group_by: str, value: str, stat: Stat) -> str:
        """Show the user a bar chart of a statistic for each group (first 30 groups)."""
        try:
            charts.append(group(group_by, value, stat).head(30))
        except (ValueError, TypeError) as e:
            return f"Error: {e}"
        return "Chart shown to the user."

    return [describe_data, group_stats, bar_chart]
