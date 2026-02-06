import pandas as pd
import json
import re
from datetime import datetime
from html import unescape
import unicodedata

# File paths
INPUT_JSON = 'sample_data.json'
OUTPUT_JSON = 'cleaned_output.json'

def remove_html_artifacts(text):
    """Remove HTML tags and decode HTML entities"""
    if pd.isna(text) or not isinstance(text, str):
        return text
    
    # Decode HTML entities (e.g., &amp; -> &)
    text = unescape(text)
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    return text

def normalize_whitespace(text):
    """Remove extra whitespace and normalize line breaks"""
    if pd.isna(text) or not isinstance(text, str):
        return text
    
    # Replace multiple spaces with single space
    text = re.sub(r' +', ' ', text)
    
    # Replace multiple newlines with single newline
    text = re.sub(r'\n+', '\n', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text

def normalize_encoding(text):
    """Normalize Unicode characters"""
    if pd.isna(text) or not isinstance(text, str):
        return text
    
    # Normalize Unicode (NFKD: compatibility decomposition)
    text = unicodedata.normalize('NFKD', text)
    
    return text

def standardize_date(date_str):
    """Convert date strings to ISO format (YYYY-MM-DDTHH:MM:SSZ)"""
    if pd.isna(date_str) or not isinstance(date_str, str):
        return None
    
    # Common date formats to handle
    formats = [
        '%Y-%m-%dT%H:%M:%S%z',      # ISO with timezone
        '%Y-%m-%dT%H:%M:%S-%z',      # ISO with timezone (dash)
        '%Y-%m-%dT%H:%M:%SZ',        # ISO UTC
        '%Y-%m-%dT%H:%M:%S',         # ISO without timezone
        '%Y-%m-%d',                  # Date only
        '%B %d, %Y',                 # "June 13, 2025"
        '%m/%d/%Y',                  # "06/13/2025"
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            # Convert to ISO format with Z (UTC)
            try:
                if dt.tzinfo is None:
                    return dt.strftime('%Y-%m-%dT%H:%M:%SZ')
                else:
                    return dt.astimezone().strftime('%Y-%m-%dT%H:%M:%SZ')
            except (ValueError, OSError):
                # Timezone conversion errors
                return None
        except ValueError:
            continue
    
    # If no format matches, return None
    return None

def clean_text(text):
    """Apply all text cleaning operations"""
    # Fill NA with empty string
    if pd.isna(text) or not isinstance(text, str):
        return ""
    
    text = normalize_encoding(text)
    
    # Decode HTML entities (including &nbsp;, &lt;, &gt;, &amp;, etc.)
    text = unescape(text)
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Collapse all whitespace sequences (spaces, tabs, newlines) to single space
    text = re.sub(r'\s+', ' ', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text

def main():
    print(f"Reading {INPUT_JSON}...")
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Convert to DataFrame
    df = pd.DataFrame(data['articles'])
    
    print(f"Processing {len(df)} articles...")
    
    # Clean text fields
    df['title'] = df['title'].apply(clean_text)
    df['content'] = df['content'].apply(clean_text)
    df['url'] = df['url'].apply(clean_text)
    
    # Standardize date formats
    df['published'] = df['published'].apply(standardize_date)
    
    # Also clean the generated_at timestamp
    if 'generated_at' in data:
        data['generated_at'] = standardize_date(data['generated_at'])
    
    # Convert DataFrame back to dictionary
    cleaned_data = {
        'generated_at': data.get('generated_at'),
        'articles': df.to_dict('records')
    }
    
    print(f"Saving cleaned data to {OUTPUT_JSON}...")
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(cleaned_data, f, indent=2, ensure_ascii=False)
    
    print("Cleaning complete!")

if __name__ == '__main__':
    main()
