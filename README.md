# CSV Chart

Aggregate a CSV file by one or more columns and render the result as a PNG chart.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python3 csv_chart.py <csv_path> --group-by <column(s)> --value <column> [options]
```

### Examples

```bash
# Total amount per region
python3 csv_chart.py sales.csv --group-by region --value amount --agg sum

# Average amount per region, sorted, top 5 only
python3 csv_chart.py sales.csv --group-by region --value amount --agg mean --sort --top 5

# Grouped bar chart across two dimensions
python3 csv_chart.py sales.csv --group-by region product --value amount --agg sum

# Line chart over time
python3 csv_chart.py sales.csv --group-by date --value amount --agg sum --chart line
```

### Options

| Flag | Description | Default |
|---|---|---|
| `--group-by` | One or two columns to group by | required |
| `--value` | Numeric column to aggregate | required |
| `--agg` | `sum`, `mean`, `count`, `min`, `max`, `median` | `sum` |
| `--chart` | `bar`, `barh`, `line` | `bar` |
| `--title` | Chart title | auto-generated |
| `--output` | Output PNG path | `chart.png` |
| `--top` | Keep only the top N groups by value | none |
| `--sort` | Sort groups by aggregated value | off |

The aggregated table is also printed to stdout.
