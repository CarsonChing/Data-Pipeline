## Data Pipeline Overview

This project demonstrates a simple text-cleaning and validation pipeline for news-style JSON data.

### Files

- **`sample_data.json`**: Raw input data with metadata and an `articles` array.
- **`cleaner.py`**: Cleans and normalizes the raw data, then writes `cleaned_output.json`.
- **`validator.py`**: Validates and de-duplicates `cleaned_output.json`, overwrites it in place, and writes `quality_report.txt`.
- **`cleaned_output.json`**: Cleaned and standardized article data (created by `cleaner.py`, then updated by `validator.py`).
- **`quality_report.txt`**: Human-readable summary of data quality and validation results.
- **`.gitignore`**: Git ignore rules for this folder.

### Cleaning Step (`cleaner.py`)

`cleaner.py` does the following:

- **Reads** `sample_data.json` using pandas and the standard library.
- **Cleans text fields** (`title`, `content`, `url`):
  - Normalizes Unicode.
  - Decodes HTML entities (e.g. `&lt;`, `&gt;`, `&amp;`, `&nbsp;`).
  - Strips HTML tags.
  - Collapses all whitespace (spaces, tabs, newlines) to single spaces.
  - Fills missing values with empty strings.
- **Standardizes dates**:
  - Converts known date formats to ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ`).
  - Returns `None` for unparseable or invalid dates.
- **Writes** the result to `cleaned_output.json`.

Run:

```bash
python cleaner.py
```

### Validation Step (`validator.py`)

`validator.py` assumes `cleaned_output.json` exists and then:

- **Validates required fields**: `title`, `content`, `url` must be present and non-empty.
- **Validates `published`**: must be ISO-8601 or `None`.
- **Validates URLs**: simple regex-based `http`/`https` URL check.
- **Checks content length**: `content` must be at least 120 characters.
- **Drops invalid records** and **deduplicates** by `(url, title)` (keeps first occurrence).
- **Overwrites** `cleaned_output.json` with only valid, deduplicated records.
- **Generates** `quality_report.txt` with:
  - Total records processed.
  - Valid vs. invalid counts.
  - Completeness per field.
  - Counts for each validation error type (including zeros).
  - List of invalid records and reasons.

Run:

```bash
python validator.py
```

After `validator.py` finishes, the console prints a short message pointing to `quality_report.txt` and confirming that `cleaned_output.json` was overwritten.

