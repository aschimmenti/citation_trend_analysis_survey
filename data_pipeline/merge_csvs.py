#!/usr/bin/env python3

import pandas as pd
import os
import glob
from pathlib import Path

def merge_csv_files(survey_folder):
    """
    Merge all CSV files in the Survey folder into a single CSV with all unique columns.
    """
    # Get all CSV files in the Survey folder (excluding subfolders)
    csv_files = []
    survey_path = Path(survey_folder)
    
    for file_path in survey_path.glob("*.csv"):
        if file_path.is_file():
            csv_files.append(str(file_path))
    
    print(f"Found {len(csv_files)} CSV files to merge:")
    for file in csv_files:
        print(f"  - {os.path.basename(file)}")
    
    # Read all CSV files and collect all unique column names
    all_dataframes = []
    all_columns = set()
    
    for csv_file in csv_files:
        try:
            print(f"\nReading {os.path.basename(csv_file)}...")
            df = pd.read_csv(csv_file, encoding='utf-8')
            print(f"  Columns: {list(df.columns)}")
            print(f"  Rows: {len(df)}")
            
            # Add source file column to track where each row came from
            df['source_file'] = os.path.basename(csv_file)
            
            all_columns.update(df.columns)
            all_dataframes.append(df)
            
        except Exception as e:
            print(f"  Error reading {csv_file}: {e}")
            continue
    
    print(f"\nAll unique columns found: {sorted(all_columns)}")
    
    # Create a unified dataframe with all columns
    if all_dataframes:
        # Reindex all dataframes to have the same columns
        unified_columns = sorted(all_columns)
        
        for i, df in enumerate(all_dataframes):
            # Add missing columns with empty values
            for col in unified_columns:
                if col not in df.columns:
                    df[col] = ''
            
            # Reorder columns to match unified structure
            all_dataframes[i] = df[unified_columns]
        
        # Concatenate all dataframes
        merged_df = pd.concat(all_dataframes, ignore_index=True)
        
        print(f"\nMerged dataframe created:")
        print(f"  Total rows: {len(merged_df)}")
        print(f"  Total columns: {len(merged_df.columns)}")
        
        # Save merged CSV
        output_file = os.path.join(survey_folder, 'merged_papers.csv')
        merged_df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"  Saved to: {output_file}")
        
        # Print column summary
        print(f"\nFinal columns in merged CSV:")
        for i, col in enumerate(unified_columns, 1):
            non_empty = (merged_df[col] != '').sum()
            print(f"  {i:2d}. {col}: {non_empty} non-empty values")
        
        return merged_df, output_file
    
    else:
        print("No valid CSV files found to merge.")
        return None, None

if __name__ == "__main__":
    survey_folder = "/home/aschimmenti/Desktop/Survey"
    merged_df, output_file = merge_csv_files(survey_folder)
    
    if merged_df is not None:
        print(f"\n✅ Successfully merged {len(merged_df)} records from all CSV files!")
        print(f"📁 Output saved to: {output_file}")
    else:
        print("❌ Failed to merge CSV files.")