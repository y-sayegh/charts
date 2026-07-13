# Charts

Aggregate tabular data by one or more columns and render the result as a PNG chart. Two data sources are supported:

- [csv_chart.py](csv_chart.py) — reads from a local CSV file.
- [supabase_chart.py](supabase_chart.py) — reads from a Supabase table via the [PostgREST](https://postgrest.org/) web service (plain HTTP, no `supabase-py` client).

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## CSV Chart

### Usage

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

## Supabase Chart

Reads rows straight from a Supabase table's REST API (`<SUPABASE_URL>/rest/v1/<table>`), so no extra client library is required beyond `requests`.

### Setup

Set your project credentials as environment variables (or pass `--url`/`--key` on each run):

```bash
export SUPABASE_URL=https://xxxx.supabase.co
export SUPABASE_KEY=your-service-or-anon-key
```

The key needs `select` access to the target table (an anon key works if row-level security policies allow reads, otherwise use a service role key).

### Usage

```bash
python3 supabase_chart.py <table> --group-by <column(s)> --value <column> [options]
```

### Examples

```bash
# Total amount per region
python3 supabase_chart.py sales --group-by region --value amount --agg sum

# Average amount per region, sorted, top 5 only
python3 supabase_chart.py sales --group-by region --value amount --agg mean --sort --top 5

# Grouped bar chart across two dimensions
python3 supabase_chart.py sales --group-by region product --value amount --agg sum

# Line chart over time, fetching only the needed columns
python3 supabase_chart.py sales --group-by date --value amount --agg sum --chart line --select "date,amount"

# Explicit credentials instead of env vars
python3 supabase_chart.py sales --group-by region --value amount --url https://xxxx.supabase.co --key $SUPABASE_KEY
```

### Supabase-specific options

| Flag | Description | Default |
|---|---|---|
| `--url` | Supabase project URL | `$SUPABASE_URL` |
| `--key` | Supabase API key | `$SUPABASE_KEY` |
| `--select` | Comma-separated columns to fetch | `*` (all columns) |
| `--limit` | Maximum number of rows to fetch | all rows (paginated) |

## Shared options

Both scripts support the same aggregation and chart-rendering flags:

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
