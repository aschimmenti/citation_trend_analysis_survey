#!/usr/bin/env python3
"""
Citation Enrichment Script

This script processes CSV files in the citations folder, queries the OpenCitations
SPARQL endpoint to get title and publication date for each citing_entity, and 
saves enriched CSV files in the citations_with_metadata folder.
"""

import csv
import os
import glob
from SPARQLWrapper import SPARQLWrapper, JSON
import time
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# SPARQL endpoint
SPARQL_ENDPOINT = "https://sparql.opencitations.net/meta"

def query_opencitations(citing_entity_uri):
    """Query OpenCitations SPARQL endpoint for title and publication date"""
    sparql_query = f"""
    PREFIX datacite: <http://purl.org/spar/datacite/>
    PREFIX dcterms: <http://purl.org/dc/terms/>
    PREFIX literal: <http://www.essepuntato.it/2010/06/literalreification/>
    PREFIX prism: <http://prismstandard.org/namespaces/basic/2.0/>

    SELECT ?title ?pub_date {{
        <{citing_entity_uri}> dcterms:title ?title;
    prism:publicationDate ?publicationDate.
    BIND(STR(?publicationDate) AS ?pub_date)
    }}
    """
    
    try:
        sparql = SPARQLWrapper(SPARQL_ENDPOINT)
        sparql.setQuery(sparql_query)
        sparql.setReturnFormat(JSON)
        

        results = sparql.query().convert()
        print(results)
        
        # Debug: Print raw results
        logger.debug(f"Raw results for {citing_entity_uri}: {results}")
        
        if results.get("results", {}).get("bindings"):
            result = results["results"]["bindings"][0]
            title = result.get("title", {}).get("value", "")
            pub_date = result.get("pub_date", {}).get("value", "")
            logger.info(f"Found metadata for {citing_entity_uri}: title='{title}', pub_date='{pub_date}'")
            return title, pub_date
        else:
            logger.warning(f"No results found for {citing_entity_uri}")
            return "", ""
            
    except Exception as e:
        logger.error(f"Error querying {citing_entity_uri}: {e}")
        return "", ""

def process_csv_file(csv_file_path, output_dir):
    """Process a single CSV file and enrich it with metadata"""
    
    filename = os.path.basename(csv_file_path)
    output_path = os.path.join(output_dir, filename)
    
    logger.info(f"Processing {filename}")
    
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            
            # Prepare output data
            output_rows = []
            
            for row_num, row in enumerate(reader, 1):
                # Handle field names with spaces
                citation = row.get('citation', row.get(' "citation" ', '')).strip().strip('"')
                citing_entity = row.get('citing_entity', row.get(' "citing_entity" ', '')).strip().strip('"')
                original_title = row.get('title', row.get(' "title" ', '')).strip().strip('"')
                
                logger.info(f"Processing row {row_num}: {citing_entity}")
                
                # Skip empty citing_entity
                if not citing_entity:
                    logger.warning(f"Empty citing_entity in row {row_num}, skipping")
                    continue
                
                # Query for metadata
                title, pub_date = query_opencitations(citing_entity)
                
                # Create enriched row
                enriched_row = {
                    'citation': citation,
                    'citing_entity': citing_entity,
                    'title': title,
                    'pubdate': pub_date
                }
                
                output_rows.append(enriched_row)
                
                # Add delay to avoid overwhelming the endpoint
                time.sleep(0.5)
            
            # Write enriched data to output file
            with open(output_path, 'w', newline='', encoding='utf-8') as outfile:
                fieldnames = ['citation', 'citing_entity', 'title', 'pubdate']
                writer = csv.DictWriter(outfile, fieldnames=fieldnames)
                
                writer.writeheader()
                writer.writerows(output_rows)
                
            logger.info(f"Saved enriched data to {output_path}")
            
    except Exception as e:
        logger.error(f"Error processing {csv_file_path}: {e}")

def main():
    """Main function to process all CSV files in the citations folder"""
    
    # Create output directory
    output_dir = "citations_with_metadata"
    os.makedirs(output_dir, exist_ok=True)
    
    # Find all CSV files in the citations folder
    csv_files = glob.glob("citations/*.csv")
    
    if not csv_files:
        logger.error("No CSV files found in the citations folder")
        return
    
    logger.info(f"Found {len(csv_files)} CSV files to process")
    
    # Process each CSV file
    for csv_file in csv_files:
        process_csv_file(csv_file, output_dir)
        logger.info(f"Completed processing {csv_file}")
    
    logger.info("All files processed successfully")

if __name__ == "__main__":
    main()