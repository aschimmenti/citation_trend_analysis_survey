#!/usr/bin/env python3

import pandas as pd
import os
import re
from datetime import datetime

def normalize_date(date_str):
    """
    Normalize different date formats to YYYY-MM-DD format.
    Handles formats like:
    - 11/Jul/2025
    - 2024-05-24
    - 2024
    - 2023-03
    - 2022-12-29
    """
    if not date_str or pd.isna(date_str):
        return ''
    
    date_str = str(date_str).strip()
    if not date_str:
        return ''
    
    try:
        # Format: 2024.0, 2022.0 (float format from pandas)
        if re.match(r'^\d{4}\.0$', date_str):
            year = date_str.split('.')[0]
            return year + '-01-01'
        
        # Format: 11/Jul/2025, 02/Jul/2025, etc.
        elif re.match(r'\d{1,2}/[A-Za-z]{3}/\d{4}', date_str):
            return datetime.strptime(date_str, '%d/%b/%Y').strftime('%Y-%m-%d')
        
        # Format: 2024-05-24 (already normalized)
        elif re.match(r'\d{4}-\d{2}-\d{2}', date_str):
            return date_str
        
        # Format: 2024-05 (year-month)
        elif re.match(r'\d{4}-\d{2}$', date_str):
            return date_str + '-01'  # Add day as 01
        
        # Format: 2024 (year only)
        elif re.match(r'^\d{4}$', date_str):
            return date_str + '-01-01'  # Add month and day as 01
        
        # Format: 2023-03-09, 2022-12-29 (already normalized)
        elif re.match(r'\d{4}-\d{1,2}-\d{1,2}', date_str):
            # Parse and reformat to ensure consistent formatting
            dt = datetime.strptime(date_str, '%Y-%m-%d')
            return dt.strftime('%Y-%m-%d')
        
        # If none of the patterns match, return as is
        else:
            return date_str
            
    except (ValueError, TypeError):
        # If parsing fails, return the original string
        return date_str

def extract_title_and_date(input_file, output_file):
    """
    Extract only title and publication date columns from the merged CSV.
    """
    print(f"Reading merged CSV from: {input_file}")
    df = pd.read_csv(input_file, encoding='utf-8')
    
    print(f"Original CSV has {len(df)} rows and {len(df.columns)} columns")
    
    # Create a new DataFrame with standardized columns
    result_df = pd.DataFrame()
    
    # Extract title from various title columns
    title_columns = ['title', 'Title', 'Item Title']
    title_values = []
    
    for _, row in df.iterrows():
        title = ''
        # Check each possible title column and use the first non-empty one
        for col in title_columns:
            if col in df.columns and pd.notna(row[col]) and str(row[col]).strip():
                title = str(row[col]).strip()
                break
        title_values.append(title)
    
    # Extract publication date from various date columns (prioritizing pubdate over Updated)
    date_columns = ['pubdate', 'pub_date', 'date', 'Year', 'Publication Year', 'year', 'PublicationDate', 'Updated']
    date_values = []
    
    for _, row in df.iterrows():
        date = ''
        # Check each possible date column and use the first non-empty one
        for col in date_columns:
            if col in df.columns and pd.notna(row[col]) and str(row[col]).strip():
                date = str(row[col]).strip()
                break
        # Normalize the date format
        normalized_date = normalize_date(date)
        date_values.append(normalized_date)
    
    # Create the result DataFrame
    result_df['title'] = title_values
    result_df['publication_date'] = date_values
    
    # Remove rows where both title and date are empty
    result_df = result_df[(result_df['title'] != '') | (result_df['publication_date'] != '')]
    
    # Save the result
    result_df.to_csv(output_file, index=False, encoding='utf-8')
    
    print(f"\nExtracted data:")
    print(f"  Total rows: {len(result_df)}")
    print(f"  Rows with title: {(result_df['title'] != '').sum()}")
    print(f"  Rows with publication date: {(result_df['publication_date'] != '').sum()}")
    print(f"  Rows with both title and date: {((result_df['title'] != '') & (result_df['publication_date'] != '')).sum()}")
    print(f"  Saved to: {output_file}")
    
    # Show a sample of the data
    print(f"\nSample of extracted data:")
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    pd.set_option('display.max_colwidth', 80)
    print(result_df.head(10))
    
    return result_df

if __name__ == "__main__":
    input_file = "/home/aschimmenti/Desktop/Survey/merged_papers.csv"
    output_file = "/home/aschimmenti/Desktop/Survey/title_date_only.csv"
    
    extracted_df = extract_title_and_date(input_file, output_file)
    
    print(f"\n✅ Successfully created title and date CSV with {len(extracted_df)} records!")
    print(f"📁 Output saved to: {output_file}")