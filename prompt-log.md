# Simple cursor rule design
_Exported on 2/6/2026 at 17:58:39 GMT+8 from Cursor (2.4.28)_

---

**User**

create a simple cursor rule, to keep code simple and useful, leave a few important notes only, but rember to keep file paths, configurations at the top

---

**Cursor**

I’ll create a lightweight Cursor rule for this workspace that nudges the assistant to keep changes simple and high-signal, while also ensuring **file paths and configuration details appear at the top** of responses. First I’ll check whether you already have a `.cursor/rules` setup, then I’ll add a single concise rule file.

I don’t see a `.cursor/` folder in this workspace yet, so I’ll create `.cursor/rules/` and add one always-on rule that keeps things simple, high-signal, and explicitly asks for **file paths/config at the top** of responses.

Creating `.cursor/` is being blocked by sandbox permissions in this environment (even though it’s inside your workspace). Next I’ll rerun the directory creation with full permissions, then write the `.mdc` rule file.

## Cursor rule added

- **Rule file**: `.cursor/rules/simple-useful.mdc`
- **Applies**: **always** (`alwaysApply: true`)
- **Key behavior**: Keep code simple/useful, and **put file paths + config details at the top** of responses.

If you want it to apply only to certain files (e.g. `**/*.py`), tell me what globs you want and I’ll switch it from `alwaysApply` to `globs`.

---

**User**

create git ignore for this folder

---

**Cursor**

### .gitignore created

- **New file**: `.gitignore` in the project root.
- **Ignored items**: macOS junk (`.DS_Store`), Python cache/venvs, IDE folders, `.cursor/`, and common logs/temp files.

---

**User**

create a cleaner.py that reads sample_data.json with pandas and do the following: 
- Remove extra whitespace and HTML artifacts
- Normalize text encoding
- Standardize date formats to ISO format
- Handle special characters appropriately
store data in cleaned_output.json

---

**Cursor**

Reviewing `sample_data.json` to understand its structure, then creating `cleaner.py`.


Creating `cleaner.py` to clean the data:


Created `cleaner.py`. Verifying it runs:


Verifying the cleaned output:


### Script created and tested

- **File**: `cleaner.py`
- **Output**: `cleaned_output.json`

**Features implemented:**
- Removes HTML tags and decodes HTML entities
- Normalizes whitespace (multiple spaces/newlines → single)
- Normalizes Unicode encoding (NFKD)
- Standardizes dates to ISO format (`YYYY-MM-DDTHH:MM:SSZ`)
- Handles special characters via Unicode normalization

**Results:**
- Processed 9 articles
- Dates converted to ISO format (e.g., `2025-06-13T17:00:39Z`)
- Text fields cleaned and normalized

Run with: `python cleaner.py`

---

**User**

for function clean_text, you should do HTML entity mapping including " ", "<", ">", "&" etc, also fill na with empty string, also collapse whitespaces

---

**Cursor**

Updating `clean_text` to handle HTML entities, fill NA with empty strings, and collapse whitespace.


Updating `clean_text` to handle HTML entities, fill NA with empty strings, and collapse whitespace:


Testing the updated function:


### Updated `clean_text` function

**Changes made:**
- **Fill NA with empty string**: Returns `""` for NA/NaN values
- **HTML entity mapping**: Uses `unescape()` to decode `&nbsp;`, `&lt;`, `&gt;`, `&amp;`, etc.
- **Collapse whitespaces**: Replaces all whitespace sequences (spaces, tabs, newlines) with a single space using `\s+`

The function now handles HTML entities, fills NA values, and collapses whitespace. Script tested and working.

---

**User**

when there are errors in steps like time-zone formating, return None instead of uncleaned value

---

**Cursor**

Updating `standardize_date` to return `None` on parsing errors instead of the original value.


Updating `standardize_date` to return `None` on parsing or timezone errors:


Testing the updated function:


### Updated `standardize_date` function

**Changes:**
- Returns `None` for NA/NaN or non-string inputs (instead of the original value)
- Returns `None` when no date format matches (instead of the original value)
- Returns `None` on timezone conversion errors (`ValueError`, `OSError`)

The function now returns `None` for any parsing or timezone formatting errors, ensuring only successfully parsed dates are included in the output. Script tested and working.

---

**User**

lastly, move all file path to top

---

**Cursor**

Adding file-path constants at the top and using them in `main()`.


**Updates in `cleaner.py`**

- **Top of file (after imports):** Added path constants:
  - `INPUT_JSON = 'sample_data.json'`
  - `OUTPUT_JSON = 'cleaned_output.json'`
- **`main()`:** Uses `INPUT_JSON` and `OUTPUT_JSON` instead of string literals; print messages use these names.

All file paths are now defined at the top. Script runs successfully.

---

**User**

now write a validator.py that:
- Checks for required fields (title, content, url)
- Validates published is either in ISO format or None
- Validates URL format
- Checks content length minimums (>=120chars)
- Flags invalid records with reasons

---

**Cursor**

Checking the data structure, then creating `validator.py`.


Creating `validator.py`.


Summary of what’s in place:

**File:** `validator.py`

**Paths/config at top:**  
- `INPUT_JSON = 'cleaned_output.json'`  
- `MIN_CONTENT_LENGTH = 120`

**Checks:**
- **Required fields:** `title`, `content`, `url` must exist and be non-empty (after strip).
- **published:** Must be `None` or a string matching ISO 8601 (e.g. `2025-06-13T17:00:39Z`), with optional fractional seconds and timezone.
- **URL:** Parsed with `urlparse`; scheme must be `http` or `https` and `netloc` non-empty.
- **Content length:** `len(content) >= 120`.

**Invalid records:** For each record that fails any check, the script prints index, a short title preview, and a list of reasons (e.g. missing field, invalid URL, bad date, content too short).

Run: `python validator.py`.  
On your current `cleaned_output.json`, all 9 records are reported valid.

---

**User**

don't use urlparse, just use re

---

**Cursor**

Updates made:

- **Removed** the `urllib.parse` import.
- **Added** `URL_PATTERN = re.compile(r'^https?://[^\s/][^\s]*$', re.IGNORECASE)` at the top with the other config.
- **Replaced** `is_valid_url` so it only checks the string with `URL_PATTERN.match(value)` (and that `value` is non-empty after strip).

The regex requires `http://` or `https://`, then a non-empty host (no leading `/`), and no whitespace. Validator still reports all 9 records as valid.

---

**User**

not only print invalid, but delete those lines. also deduplicate with "url" and "title"

---

**Cursor**

Updating the validator to remove invalid records, deduplicate by (url, title), and write the result to an output file.


Summary of changes:

**File paths (top of file)**  
- `OUTPUT_JSON = 'validated_output.json'`

**Behavior**  
1. **Invalid records**  
   - Still print index, title snippet, and reasons for each invalid record.  
   - Invalid records are no longer kept: only valid records are written.

2. **Deduplication**  
   - Dedupe by the pair `(url, title)`; first occurrence is kept.  
   - If any duplicates are dropped, a line is printed: `Dropped N duplicate(s) (url + title).`

3. **Output**  
   - Writes the validated, deduped list to `OUTPUT_JSON`, preserving `generated_at` and the `articles` structure.  
   - Final line: `Wrote N records to validated_output.json.`

With your current `cleaned_output.json`, all 9 records are valid and unique, so the script prints the validated count and writes 9 records to `validated_output.json`.

---

**User**

output file should have same name with input file, overwrite it

---

**Cursor**

Update applied: `OUTPUT_JSON` is set to `INPUT_JSON`, so the validator now overwrites the input file (e.g. `cleaned_output.json`) with the validated, deduped data.

---

**User**

instead of printing, create quality_report.txt that records all checking results (even nothing is invalid). Also record these:
- Total records processed
- Valid vs. invalid counts
- Completeness percentage per field
- Common validation failures

---

**Cursor**

Updating the validator to write a `quality_report.txt` with the requested metrics.


Summary of changes:

**File path (top)**  
- `QUALITY_REPORT = 'quality_report.txt'`

**Behavior**  
- All previous console output is written to `quality_report.txt` instead of being printed.
- Report contents:
  - **Total records processed**
  - **Valid vs invalid counts**
  - **Completeness per field**: for `title`, `content`, `url`, `published` — count and % with a non-empty value
  - **Common validation failures**: each failure reason with its count (sorted by count, high first); `(none)` if no failures
  - **Invalid records (removed)**: same per-record detail as before (index, title snippet, reasons), or `(none)`
  - **Deduplication**: number of duplicates dropped and output path

**Completeness**  
- A field is “complete” if it exists and (for strings) is non-empty after strip; `published` is complete if present and non-null.

With your current data the report shows 9 processed, 9 valid, 0 invalid, 100% completeness on all four fields, no failures, and 0 duplicates.

---

**User**

for the quality report, list all possible errors with numbers (can be 0), instead of lesing errors only if they occur

---

**Cursor**

- **quality_report.txt behavior updated**: it now always lists **all known validation error types** with counts, even when they are 0.  
- **Error types reported** (fixed set): `"missing required field"`, `"required field empty"`, `"invalid URL format"`, `"published must be ISO datetime or None"`, `"content too short"`.

---

**User**

print a message after finishing validation, note user about the quality report and file overwrite

---

**Cursor**

- **Console message added** at the end of `main()` in `validator.py`.  
- After validation finishes, it now prints:  
  `Validation complete. Report: quality_report.txt. Data file overwritten: cleaned_output.json.`  
  so you’re explicitly notified both about the quality report and that the input JSON was overwritten.

---

**User**

now write a simple clear readme.md to describe the whole project within 1 page

---

**Cursor**

- **README created** as `README.md` in the project root.  
- It briefly explains the project, each key file, what `cleaner.py` and `validator.py` do, and how to run them, all within a single concise page.

---

**User**

in quality report, when missing text, specify what is missing

---

**Cursor**

- **Quality report updated** so that missing/empty text errors are field-specific.  
- In `quality_report.txt` under “Common validation failures (count)” you now always see counts for:
  - `missing required field: title/content/url`
  - `required field empty: title/content/url`
  - plus the other errors (`invalid URL format`, `published must be ISO datetime or None`, `content too short`), even when their counts are 0.

