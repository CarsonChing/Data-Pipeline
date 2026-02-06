import json
import re

# File paths
INPUT_JSON = 'cleaned_output.json'
OUTPUT_JSON = INPUT_JSON
QUALITY_REPORT = 'quality_report.txt'

# Validation config
MIN_CONTENT_LENGTH = 120
ISO_DATE_PATTERN = re.compile(
    r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?$'
)
URL_PATTERN = re.compile(r'^https?://[^\s/][^\s]*$', re.IGNORECASE)

# All possible validation failure types (for reporting)
POSSIBLE_FAILURE_TYPES = [
    # Missing / empty fields (field-specific)
    "missing required field: title",
    "missing required field: content",
    "missing required field: url",
    "required field empty: title",
    "required field empty: content",
    "required field empty: url",
    # Other checks
    "invalid URL format",
    "published must be ISO datetime or None",
    "content too short",
]


def is_iso_date(value):
    """True if value is None or a string in ISO 8601 datetime format."""
    if value is None:
        return True
    if not isinstance(value, str):
        return False
    return bool(ISO_DATE_PATTERN.match(value.strip()))


def is_valid_url(value):
    """True if value looks like a valid http(s) URL."""
    if value is None or not isinstance(value, str):
        return False
    value = value.strip()
    return bool(value and URL_PATTERN.match(value))


def validate_record(record, index):
    """Validate one article record. Returns list of reason strings (empty if valid)."""
    reasons = []

    # Required fields
    for field in ('title', 'content', 'url'):
        if field not in record:
            reasons.append(f"missing required field: {field}")
        elif record[field] is None or (isinstance(record[field], str) and not record[field].strip()):
            reasons.append(f"required field empty: {field}")

    # URL format
    if 'url' in record and record['url']:
        if not is_valid_url(record['url']):
            reasons.append("invalid URL format")

    # published: ISO or None
    if 'published' in record and record['published'] is not None:
        if not is_iso_date(record['published']):
            reasons.append("published must be ISO datetime or None")

    # Content length
    content = record.get('content')
    if content is not None and isinstance(content, str):
        if len(content) < MIN_CONTENT_LENGTH:
            reasons.append(f"content length {len(content)} < {MIN_CONTENT_LENGTH} chars")

    return reasons


def is_complete(record, field):
    """True if field is present and (for strings) non-empty."""
    if field not in record:
        return False
    val = record[field]
    if val is None:
        return False
    if isinstance(val, str) and not val.strip():
        return False
    return True


def failure_type(reason: str) -> str:
    """Map a detailed reason string to a normalized failure type."""
    if reason.startswith("content length"):
        return "content too short"
    # For everything else, use the exact reason string
    return reason


def main():
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)

    articles = data.get('articles', [])
    if not isinstance(articles, list):
        with open(QUALITY_REPORT, 'w', encoding='utf-8') as rf:
            rf.write("Invalid data: 'articles' is not a list\n")
        return

    total = len(articles)
    invalid = []
    valid = []
    # Initialize all possible failure types with 0 so they are always reported
    failure_counts = {ft: 0 for ft in POSSIBLE_FAILURE_TYPES}

    for i, record in enumerate(articles):
        reasons = validate_record(record, i)
        for r in reasons:
            ft = failure_type(r)
            if ft in failure_counts:
                failure_counts[ft] += 1
        if reasons:
            invalid.append({
                "index": i,
                "reasons": reasons,
                "title": record.get("title", "(no title)")[:60],
            })
        else:
            valid.append(record)

    valid_count = len(valid)
    invalid_count = len(invalid)

    # Completeness per field
    fields = ('title', 'content', 'url', 'published')
    completeness = {f: sum(1 for r in articles if is_complete(r, f)) for f in fields}
    completeness_pct = {f: (completeness[f] / total * 100) if total else 0 for f in fields}

    # Deduplicate by (url, title), keep first
    seen = set()
    deduped = []
    for record in valid:
        key = (record.get("url") or "", record.get("title") or "")
        if key in seen:
            continue
        seen.add(key)
        deduped.append(record)
    dup_count = len(valid) - len(deduped)

    # Build report
    lines = [
        "Quality Report",
        "==============",
        "",
        "Total records processed: " + str(total),
        "Valid: " + str(valid_count),
        "Invalid (removed): " + str(invalid_count),
        "",
        "Completeness (% with non-empty value):",
    ]
    for f in fields:
        lines.append(f"  {f}: {completeness[f]}/{total} ({completeness_pct[f]:.1f}%)")
    lines.extend([
        "",
        "Common validation failures (count):",
    ])
    # Always list all known failure types, even when count is 0
    for reason in POSSIBLE_FAILURE_TYPES:
        count = failure_counts.get(reason, 0)
        lines.append(f"  {count}: {reason}")
    lines.extend([
        "",
        "Invalid records (removed):",
    ])
    if invalid:
        for item in invalid:
            lines.append(f"  [{item['index']}] {item['title']}...")
            for r in item['reasons']:
                lines.append(f"       - {r}")
            lines.append("")
    else:
        lines.append("  (none)")
    lines.extend([
        "",
        f"Deduplication: dropped {dup_count} duplicate(s) (url + title).",
        f"Output: {len(deduped)} records written to {OUTPUT_JSON}.",
    ])

    with open(QUALITY_REPORT, 'w', encoding='utf-8') as rf:
        rf.write("\n".join(lines))

    out = {"generated_at": data.get("generated_at"), "articles": deduped}
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    # Notify user in console
    print(
        f"Validation complete. "
        f"Report: {QUALITY_REPORT}. "
        f"Data file overwritten: {OUTPUT_JSON}."
    )


if __name__ == '__main__':
    main()
