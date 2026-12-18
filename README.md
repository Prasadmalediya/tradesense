# DATAPULSE

### Automated Sales Intelligence & Anomaly Detection Engine

**Turn raw sales data into automated insights.**

DataPulse is an independently implemented Python portfolio project that turns a sales CSV or Excel workbook into a reviewable intelligence report. It combines auditable cleaning, sales analysis, explainable statistical anomaly detection, interactive charts, and local exports in one Streamlit application.

It works without an API key. No account, database server, cloud platform, repository connection, or deployment is required. It is an independent educational/portfolio application, not an official commercial product or a substitute for business judgment.

## Problem statement

Sales files arrive with inconsistent names, missing values, duplicate records, mixed number formats, and limited documentation. Repeating spreadsheet cleanup and chart creation makes it difficult to reproduce an analysis or explain why an unusual day was flagged.

## Solution

Upload a local file, review its recognized columns and interpretation rules, then let the pipeline clean, profile, aggregate, detect, and explain the data. Every cleaning decision is logged. Every rule-based insight links to a calculated metric. Download the results whenever you choose.

## Features

- CSV and XLSX input, worksheet selection, delimiter detection, and explicit column mapping.
- Original-data profiling: rows, columns, inferred field types, missing values, exact duplicates, invalid values, and unique products/categories/locations.
- Transparent quality indicator with a visible formula and limitations.
- Auditable cleaning with a complete downloadable change log; no default financial imputation.
- Conditional KPIs: revenue, units, distinct orders, AOV, selling price, profit, margin, discounts, products, and customers.
- Daily, weekly, and monthly trends with calendar-date and product/category filters.
- Product leaders and lower observed contributors, category growth, and geographic breakdowns when data exists.
- Anomaly Center with severity, metric, date, and product filters; actual values, expected ranges, and explanations.
- Rule-based insights with supporting evidence; optional AI wording from computed summaries only.
- Interactive Plotly line, horizontal bar, suitable donut, scatter, and anomaly-marker charts.
- Data Explorer with search, filtering, sorting, row limits, numerical statistics, and cleaning history.
- CSV, Excel, JSON, Markdown, and PDF exports, including vector report charts.
- Reproducible synthetic e-commerce generator, local batch CLI, unit tests, and Streamlit session tests.

## Tech stack

| Component | Purpose |
| --- | --- |
| Python 3.11+ | Application, automation, typed service contracts |
| Pandas / NumPy | File processing, cleaning, aggregation, robust statistics |
| Streamlit | Responsive local dashboard and session state |
| Plotly | Interactive analytical charts |
| OpenPyXL | Excel input and formatted workbook exports |
| ReportLab | PDF layout and vector charts without a browser export dependency |
| python-dotenv | Optional server-side configuration |
| pytest / pypdf | Development tests and PDF content checks |

Scikit-learn is intentionally not required: the default detector uses transparent statistical rules, so no fitted machine-learning model or unexplained model score is necessary. Dependencies are pinned in `requirements.txt`; testing dependencies are in `requirements-dev.txt`.

## Installation

Extract `DataPulse.zip`, install Python 3.11 or newer, and open a terminal in the extracted folder.

**Windows PowerShell**

```powershell
cd DataPulse
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**macOS / Linux**

```bash
cd DataPulse
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open **http://127.0.0.1:8501**. Stop with Ctrl+C. With an already activated virtual environment, the short commands are:

```bash
pip install -r requirements.txt
streamlit run app.py
```

No `.env` is needed for local analytics. If port 8501 is occupied:

```bash
python -m streamlit run app.py --server.port 8503
```

The checked-in Streamlit configuration binds the app to loopback and disables usage telemetry. Run commands from the project root so this configuration is applied. The file watcher is disabled; restart after changing Python source.

## Demo dataset

Click **Generate Demo Dataset** in the sidebar or **Explore the demo** on the welcome screen. It produces 1,000–5,000 rows, including ten deliberate exact duplicates. The default is 2,400 rows; cleaning retains 2,390. Change the row count and random seed in Settings.

The generated products, cities, regions, order IDs, and customer IDs are synthetic. There are no real customer identities, businesses, or private source datasets. Deliberate patterns include a high-volume/high-revenue day, a deeply discounted low-revenue day, large transaction rows, unusual discounts, and a few missing or invalid cells.

The UI generates a 90-day range ending today. The bundled `data/sample_sales.csv` uses a fixed seed and a fixed end date of September 30, 2026 for reproducibility. It can also be uploaded through the normal file workflow. For that snapshot, use **All data** or a matching custom range; date presets use the current calendar date.

Regenerate the bundled synthetic file locally:

```bash
python scripts/generate_sample.py
```

This replaces only the bundled sample file with newly generated synthetic records using the same seed and fixed date range.

## Input format and column recognition

Each row represents a transaction/order line. The first row must contain unique, nonempty headers. At least one usable revenue or quantity field is required. Other fields enable additional analyses.

| Logical field | Recognized examples | Meaning |
| --- | --- | --- |
| Date | Date, Order Date, Sales Date, Transaction Date | Date/time of a record |
| Product | Product, Product Name, Item, SKU | Product label or code |
| Category | Category, Product Category, Department | Grouping label |
| Subcategory | Subcategory, Sub Category | Optional detail |
| City / State / Region / Country | City, Province, Sales Region, Nation | Optional location dimensions |
| Quantity | Units, Quantity, Qty, Units Sold | Row-level units, including legitimate returns |
| Revenue | Revenue, Sales, Sales Amount, Net Sales | Row-level monetary amount, not a unit price |
| Price | Price, Unit Price, Selling Price | Unit price; not silently used as revenue |
| Cost | Cost, Total Cost, Cost Amount | Retained numeric field; unit/total semantics are not guessed |
| Profit | Profit, Net Profit, Gross Profit | Supplied row-level profit |
| Discount | Discount, Discount Rate, Discount Percent | A rate, not an absolute monetary deduction |
| Customer | Customer, Customer ID, Customer Name | Identifier; no customer value is sent automatically to AI |
| Order ID | Order ID, Order Number, Invoice ID | Distinct order identifier |

Aliases are explicit, not fuzzy guesses. Ambiguous matches are shown for review. You can override any mapping or leave fields unmapped; unmapped fields are preserved under normalized, non-conflicting names and are not silently used as metrics. Never map a price to revenue unless it really represents a line amount.

**File limits:** 10 MB, 50,000 rows, 50 columns, and 500,000 cells. XLSX expanded content is limited to 50 MB. Unsupported types, macro-enabled workbooks, malformed CSV records, duplicate headers, oversized cells, and invalid workbooks receive readable errors. Excel formulas are not executed; only saved cached values are read. Format Excel date cells as dates instead of leaving unformatted serial numbers. The internal `_source_row` column name is reserved.

## Data cleaning and profiling

The upload review makes interpretation choices explicit:

- Month-first or day-first parsing for ambiguous dates. Timestamp inputs are converted to UTC calendar dates. Date-only inputs retain their date.
- Dot-decimal formats such as `1,234.56` and `1,23,456.78`, or comma-decimal formats such as `1.234,56`.
- Rates represented as fractions (`0.10`) or percentages (`10`). Values explicitly ending in `%` are divided by 100 in either mode.
- Preserve negative revenue/quantity as possible returns, or treat those values as invalid. Negative profit is legitimate and retained. Negative price/cost and discount rates outside 0–1 are invalid.
- Standardize matching category/product/location label casing to the most frequent existing spelling, or keep the labels separate. Customer/order identifiers keep their casing and string identity.
- Optional missing revenue derivation as **quantity × unit price before discounts/tax**, explicitly off by default. Review its suitability before enabling it.

Exact duplicates are identified from the original rows before whitespace and type normalization. Other near-duplicates are not removed. Missing markers include blank, `null`, `none`, `nan`, and `n/a`; the text `NA` is preserved because it can be a legitimate code. Numeric parsing strips supported currency symbols/codes and validates grouping separators. Unknown values are not guessed.

Invalid typed values become missing while their rows remain present. No zero/mean/median values are substituted into money fields. The change log records source row, column, original value, resulting value, and action. Source rows are logical record positions plus the header, not necessarily physical line numbers for multiline CSV fields. The original uploaded file is never modified.

**Quality indicator**

```text
score = max(0, 100 × (1 − missing_cell_fraction
                       − duplicate_row_fraction
                       − invalid_cell_fraction))
```

Missing and duplicate fractions use the original file. Invalid-cell fraction uses the retained input rows and original column count, before derived fields. These are heuristic, equally weighted penalties with different denominators. The score is an application-generated descriptive indicator, not scientific confidence, a statistical test, or a certification that the data is correct. Numerical inference for unmapped profile columns uses up to 200 nonmissing values and does not convert those columns.

## KPI definitions and missing values

| KPI | Calculation |
| --- | --- |
| Total revenue / units / profit | Sum of valid values in the current selection |
| Orders | Distinct nonmissing order IDs; never a row count |
| AOV | Average order revenue across orders with revenue on every included line, after active filters |
| Average selling price | Sum of revenue / net units over rows with both values; positive unit denominator required |
| Profit margin | Sum of profit / sum of revenue over rows with both values; positive revenue denominator required |
| Average discount | Unweighted mean of valid row-level discount rates |
| Products / customers | Distinct nonmissing labels/identifiers |
| Revenue contribution | Group revenue / total selected net revenue, including revenue from unassigned groups in the denominator |

Coverage notes explain excluded rows. No profit margin appears when profit is unavailable. Groups whose metric values are all missing remain missing, not zero. Grouped charts omit missing group labels; overall KPIs can still include those rows. Donut percentages cover only the categories plotted, whereas table revenue shares use total selected net revenue.

Date filters use today's calendar date. **All data** retains undated rows in non-time KPIs; any active date range excludes them. Weekly buckets start Monday; monthly buckets start on the first day of the month. No unobserved dates are filled with zero sales. Category growth compares the final seven calendar days with the previous seven only when all fourteen dates contain usable dataset-level revenue observations; an unavailable category/window has no invented growth rate.

## Anomaly detection method

The default is a **past-only rolling median / median absolute deviation (MAD)** rule:

1. Aggregate daily revenue, distinct orders, and product quantity (or product revenue when quantity is unavailable).
2. Take up to the previous 14 observed values, requiring at least seven. Exclude the current value.
3. Expected value = historical median. MAD = median absolute distance from that median.
4. Threshold = `max(3 × 1.4826 × MAD, 0.35 × abs(median), 1)`.
5. Flag values outside median ± threshold. Clamp the lower bound to zero only when the observed metric is nonnegative.
6. Assign High severity when the absolute difference is at least twice the threshold; other time-series candidates are Medium.

The scale floor handles constant or near-constant baselines. Missing dates are not interpreted as zero. The window contains **observations**, not necessarily fourteen consecutive calendar days. These bands are descriptive thresholds, not calibrated prediction/confidence intervals or p-values. Seasonality is not modeled.

**Row-level checks:** revenue and valid discount rates use selection-wide IQR fences with at least 20 observations. Bounds are `Q1 − distance` and `Q3 + distance`, where distance is the larger of `1.5 × IQR` and a scale floor (`35% of abs(median)`, with minimum 1 for amounts or 0.05 for discount fractions). Large amount candidates receive High severity beyond `max(3 × IQR, 2 × floor)`; other row outliers are Low. Product price mix can create false positives.

Missing/invalid field patterns and unobserved dates create separate quality alerts. Anomaly Center shows dates, product, method, source rows or aggregation scope, actual, expected, descriptive bounds, and deviation. Percentage deviation is omitted for a zero expected value. Discount actuals/bounds are fractions: `0.10` means 10%.

No cause, fraud conclusion, marketing attribution, or business failure is inferred. Multiple rules may flag the same event. The number of alerts is not the number of distinct incidents.

## Automation and architecture

The workflow runs on upload or demo generation. Filters reuse the cleaned workspace; analysis and reports are cached in the current session and invalidated when their inputs change. No global user-data cache or upload directory is used. Closing/reloading a session may clear it; export anything you want to retain.

```mermaid
flowchart TD
    A[Local CSV or XLSX] --> B[Mapping and auditable cleaning]
    B --> C[Profile and sales metrics]
    C --> D[Statistical candidates and evidence]
    D --> E[Dashboard and reports]
    D --> F[Optional AI wording]
```

The pure `src/` services do not depend on Streamlit. The UI orchestrates them through typed dataclasses, and exporters consume the same calculated results. This makes the pipeline usable both interactively and from the command line.

**Batch analysis, without AI:**

```bash
python scripts/run_analysis.py --input data/sample_sales.csv --output exports
python scripts/run_analysis.py --demo --output exports/demo
```

Options include `--sheet`, `--day-first`, and `--currency`. Ambiguous mappings are rejected in batch mode so they can be reviewed in the dashboard. The CLI writes six local files: five report/data formats plus the cleaning log. Re-running with the same output directory replaces those named exports. It does not schedule jobs, contact AI, publish, or upload anything.

## Project structure

| Path | Responsibility |
| --- | --- |
| `app.py` | Application entry, navigation, session orchestration, filters |
| `src/data_loader.py` | Bounded CSV/XLSX reading and workbook selection |
| `src/schema.py`, `src/models.py` | Aliases, validation contracts, typed data models |
| `src/data_cleaner.py`, `src/data_profiler.py` | Logged transformations and transparent quality metrics |
| `src/analytics.py` | Conditional KPIs, trends, grouped results, growth |
| `src/anomaly_detector.py` | Past-only robust rolling rules, IQR, quality alerts |
| `src/insight_engine.py`, `src/pipeline.py` | Evidence-backed narratives and orchestration |
| `src/ai_service.py` | Optional replaceable server-side wording provider |
| `src/exporters.py`, `src/report_generator.py` | CSV, Excel, JSON, Markdown, PDF |
| `src/sample_data.py`, `data/sample_sales.csv` | Original reproducible synthetic data |
| `ui/` | Dashboard, Explorer, Analytics, Anomalies, Insights, Reports, Settings, upload review, charts, styles |
| `utils/` | Safe numbers, file limits, JSON serialization, formatting |
| `scripts/` | Batch analysis, fixture generation, source audit |
| `tests/` | Unit, integration, report, provider, and Streamlit session tests |
| `.streamlit/config.toml` | Loopback serving, theme, upload cap, disabled telemetry |
| `docs/` | Interview guide and verification notes |

## Optional AI configuration

Local analytics works perfectly without AI. To enable optional wording, copy the configuration example:

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

```bash
# macOS / Linux
cp .env.example .env
```

Set these values **only in your local `.env`** and restart:

```dotenv
AI_API_KEY=replace_with_your_own_key_locally
AI_MODEL=replace_with_a_supported_model_id
AI_BASE_URL=https://api.openai.com/v1
```

The provider must support JSON-object Chat Completions, `max_completion_tokens`, and `store`. There is no hardcoded model or pricing assumption. Missing key/model leaves **MODE: LOCAL ANALYTICS** active. Both configured values enable **MODE: AI-ASSISTED ANALYTICS**.

In Insights, review the exact aggregate payload before choosing **Send summary to configured AI**. This sends calculated facts and aggregate evidence, including product/category labels where present; no raw records or customer identifiers are included. Aggregated labels or amounts may still be confidential, so review the payload yourself. No request runs automatically.

The abstraction is `generate_insights(data_summary)`. `LocalInsightsProvider` passes through deterministic facts; `CompatibleInsightsProvider` makes a bounded, timed server-side request with redirects blocked. Credentials never appear in dashboard fields, exports, logs, or reports. Responses require valid referenced fact IDs and bounded strings. This structural validation does **not** prove factual correctness: AI wording is explicitly unverified, shown beside the source fact, and excluded from the formal analytical report. Change adapters without changing calculation code.

## Reports and exports

| Format | Contents |
| --- | --- |
| CSV | Full cleaned records within the active selection |
| Excel | Cleaned selection, profile, KPIs, trends, products, categories, locations, anomalies, full cleaning log, insights |
| JSON | Versioned analytical package, selected records, full anomaly list, evidence, quality/cleaning summary |
| Markdown | Twelve-section readable report with concise tables |
| PDF | Styled report, KPI summary, vector trend/product charts, category/geographic tables, anomaly summary, insights, methodology, limitations |

Quality and cleaning sections always describe the original/full source file. Time/product/category filters apply to analytical results and processed-data exports. The PDF labels this distinction. Long report tables are limited for readability; full data is available in JSON and Excel. Report narratives come from deterministic calculations, not AI.

CSV/XLSX formula-like strings are neutralized; the protective apostrophe can appear when reopening exported text. JSON preserves the original cleaned string. PDF text is escaped before entering ReportLab markup. Reports embed the open-source Vera font supplied by the installed ReportLab dependency; no font files are copied into this source project. Unsupported characters appear as explicit Unicode escape codes. `PDF_FONT_PATH` can point to a locally installed suitable TrueType font, but complex-script shaping and font coverage must be checked visually. Unicode remains intact in CSV, Excel, JSON, and Markdown.

## Testing

Install test tools using the same virtual environment:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

On Windows without activation:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

Tests cover loading, schema aliases, exact duplicates, missing/invalid values, date/number policies, protected identifiers, quality-score arithmetic, distinct-order KPIs, paired denominators, sparse dates, rolling baseline leakage, IQR rules, reproducible demo generation, insight evidence, spreadsheet export safety, PDF content, AI error redaction, and every dashboard page in local mode. No real API credentials or external model calls are used.

Run the source privacy check before sharing:

```bash
python scripts/audit_source.py
```

See [verification notes](docs/VERIFICATION.md) for the delivered test scope.

## Screenshots

<!-- Add only your own reviewed screenshots. Suggested paths are placeholders. -->

- Placeholder: `docs/screenshots/dashboard.png`
- Placeholder: `docs/screenshots/data-explorer.png`
- Placeholder: `docs/screenshots/anomaly-center.png`
- Placeholder: `docs/screenshots/report-preview.png`

Use the synthetic demo for public screenshots. The project does not include screenshots from any company or existing application.

## Security and privacy

- Local single-user application; no authentication or tenant isolation. Do not expose it through a tunnel or public proxy.
- Uploads remain in session memory, not saved to the source tree. Streamlit cross-origin/XSRF protections remain enabled.
- No analytics telemetry, remote fonts selected by the app, automatic AI calls, git operations, cloud publishing, or deployment scripts.
- File/type/size checks, bounded workbook expansion, strict CSV field counts, safe rendering, formula-neutralized spreadsheet exports, and redacted provider errors.
- Raw/customer data can appear in local exports by design. Review exported files before sharing them yourself.
- `.env`, virtual environments, caches, uploads, reports, git metadata, and archives are ignored. Only `.env.example` belongs in source control.
- The source scanner is heuristic, not a security certification. Inspect any additional data or screenshots yourself before publication.

## Limitations

- Single-currency assumption with a chosen display label; no tax, exchange-rate, inventory, or campaign model.
- Statistical candidates are descriptive and can be false positives, especially with seasonality or mixed product prices. No labeled anomaly benchmark or accuracy claim is provided.
- Product/category filters can select only part of an order. AOV is explicitly calculated within that selection.
- Numeric formatting is intentionally conservative; ambiguous/unsupported text becomes missing with a logged reason. Currency codes are stripped, not converted.
- Data quality penalizes missingness, duplicates, and parse failures; it cannot validate whether a plausible-looking value is true.
- Session data is temporary. There is no database, authentication, scheduled job manager, multi-file join, automatic refresh, or immutable historical report store.
- AI text remains optional and unverified. Live provider/vision functionality is not needed; this app does not analyze images.
- Browser verification targets Chromium. PDF font coverage and international complex-script rendering need review for your chosen font.

## Interview guide

Start with the problem, walk through one uploaded file, explain why every cleaning change is logged, show how distinct-order AOV differs from average line revenue, and demonstrate the past-only anomaly baseline. Then show evidence behind an insight and run the same pipeline through the CLI. Explain the limitations honestly rather than claiming to predict causes. See [the interview walkthrough](docs/INTERVIEW_GUIDE.md).

## Future improvements

- Explicit seasonality models, change-point detection, and labeled precision/recall evaluation.
- An optional Isolation Forest comparison, with feature scaling and an explanation of its trade-offs.
- Better locale/schema presets, confirmed currency semantics, and return-aware business rules.
- More efficient streaming processing for larger files and chunked audit exports.
- Optional user-controlled local persistence and report history.
- Improved accessible chart summaries, automated accessibility checks, and multilingual PDF shaping.
- Authentication, tenancy, resource quotas, and a redesigned security boundary before any hosted use.

## License

MIT License; see [LICENSE](LICENSE). Replace the generic contributor attribution with your own appropriate attribution if desired before publishing. Third-party dependencies retain their respective licenses and are installed separately. This original implementation contains no private company data, copied proprietary application code, company logos, or third-party datasets.
