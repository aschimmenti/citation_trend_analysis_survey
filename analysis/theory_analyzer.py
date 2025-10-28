import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict, Counter
import re
import pandas as pd
from datetime import datetime
import warnings
import json
import os
warnings.filterwarnings('ignore')

class ComprehensiveTrendReporter:
    def __init__(self, df):
        self.df = df.copy()
        self.clean_and_prepare_data()
        self.define_categories()
    
    def clean_and_prepare_data(self):
        """Clean and prepare data for analysis"""
        # Handle dates
        self.df['publication_date'] = self.df['publication_date'].astype(str)
        years = []
        for date_str in self.df['publication_date']:
            try:
                if '-' in date_str and len(date_str) > 4:
                    parsed_date = pd.to_datetime(date_str, errors='coerce')
                    if pd.notna(parsed_date):
                        years.append(parsed_date.year)
                        continue
                
                year_match = re.search(r'(20\d{2})', date_str)
                if year_match:
                    years.append(int(year_match.group(1)))
                else:
                    try:
                        year = int(float(date_str))
                        if 2000 <= year <= 2030:
                            years.append(year)
                        else:
                            years.append(None)
                    except:
                        years.append(None)
            except:
                years.append(None)
        
        self.df['year'] = years
        self.df['title_clean'] = self.df['title'].str.lower()
        
        # Filter valid papers
        self.valid_df = self.df[pd.notna(self.df['year'])].copy()
        
        print(f"Dataset overview:")
        print(f"- Total papers: {len(self.df)}")
        print(f"- Papers with valid years: {len(self.valid_df)}")
        print(f"- Year range: {self.valid_df['year'].min():.0f} - {self.valid_df['year'].max():.0f}")
    
    def load_config_file(self, filename):
        """Load configuration from JSON file"""
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def define_categories(self):
        """Define comprehensive categories for analysis - loads from config files"""
        
        # Load categories from config files
        self.method_keywords = self.load_config_file('config_method_keywords.json')
        self.task_keywords = self.load_config_file('config_task_keywords.json')  
        self.domain_keywords = self.load_config_file('config_domain_keywords.json')
        self.technical_focus = self.load_config_file('config_technical_keywords.json')
        
        # Load co-occurrence patterns
        cooccurrence_data = self.load_config_file('config_cooccurrence_patterns.json')
        self.method_cooccurrence = cooccurrence_data.get('method_cooccurrence', {})
        self.task_cooccurrence = cooccurrence_data.get('task_cooccurrence', {})
        self.domain_cooccurrence = cooccurrence_data.get('domain_cooccurrence', {})
        self.technical_cooccurrence = cooccurrence_data.get('technical_cooccurrence', {})
        
        # Cultural Heritage specific keywords (kept for compatibility)
        self.ch_keywords = {
            'Digital Humanities': ['digital humanities', 'computational humanities', 'humanities computing'],
            'Cultural Heritage': ['cultural heritage', 'heritage', 'cultural', 'glam', 'museum', 'archive', 'library'],
            'Historical Texts': ['historical', 'historical texts', 'archival', 'manuscript', 'ancient'],
            'Literary Analysis': ['literary', 'literature', 'narrative', 'fiction', 'poetry', 'text analysis'],
            'Art & Music': ['art', 'art history', 'visual', 'music', 'musical', 'painting', 'sculpture']
        }
        
        self.challenge_keywords = {
            'Multilingual': ['multilingual', 'cross-lingual', 'multi-language', 'polyglot'],
            'Temporal': ['temporal', 'time', 'diachronic', 'chronological', 'evolution'],
            'Evaluation': ['evaluation', 'benchmark', 'metric', 'assessment', 'validation'],
            'Scalability': ['scalability', 'large-scale', 'big data', 'distributed'],
            'Quality': ['quality', 'accuracy', 'precision', 'recall', 'f1'],
            'Ambiguity': ['ambiguity', 'disambiguation', 'polysemy', 'uncertainty']
        }
    
    def check_cooccurrence_match(self, title_words, cooccurrence_patterns):
        """Check if any co-occurrence pattern matches in the title"""
        scores = {}
        
        for category, patterns in cooccurrence_patterns.items():
            category_score = 0
            
            for pattern in patterns:
                # Each pattern is a tuple/list of term groups
                # All groups must have at least one term present
                pattern_match = True
                pattern_score = 0
                
                for term_group in pattern:
                    group_match = False
                    for term in term_group:
                        if term in title_words:
                            group_match = True
                            pattern_score += 1
                            break
                    
                    if not group_match:
                        pattern_match = False
                        break
                
                if pattern_match:
                    # Bonus for matching more terms in the pattern
                    category_score += pattern_score
            
            if category_score > 0:
                scores[category] = category_score
        
        return scores
    
    def categorize_papers_advanced(self):
        """Advanced categorization with scoring"""
        results = []
        
        for _, row in self.valid_df.iterrows():
            title_lower = row['title_clean']
            title_words = set(title_lower.split())  # For co-occurrence matching
            
            # Exact phrase matching (original method)
            method_scores = {}
            for method, keywords in self.method_keywords.items():
                score = 0
                for kw in keywords:
                    if kw in title_lower:
                        # Weight longer, more specific phrases higher
                        score += len(kw.split()) 
                method_scores[method] = score
            
            # Co-occurrence matching for methods
            method_cooccurrence_scores = self.check_cooccurrence_match(title_words, self.method_cooccurrence)
            # Combine scores (co-occurrence gets a weight of 2 to be competitive with exact matches)
            for method, score in method_cooccurrence_scores.items():
                method_scores[method] = method_scores.get(method, 0) + (score * 2)
            
            # Task scoring with co-occurrence
            task_scores = {}
            for task, keywords in self.task_keywords.items():
                score = 0
                for kw in keywords:
                    if kw in title_lower:
                        score += len(kw.split())
                task_scores[task] = score
            
            task_cooccurrence_scores = self.check_cooccurrence_match(title_words, self.task_cooccurrence)
            for task, score in task_cooccurrence_scores.items():
                task_scores[task] = task_scores.get(task, 0) + (score * 2)
            
            # Domain scoring with co-occurrence
            domain_scores = {}
            for domain, keywords in self.domain_keywords.items():
                score = 0
                for kw in keywords:
                    if kw in title_lower:
                        score += len(kw.split())
                domain_scores[domain] = score
            
            domain_cooccurrence_scores = self.check_cooccurrence_match(title_words, self.domain_cooccurrence)
            for domain, score in domain_cooccurrence_scores.items():
                domain_scores[domain] = domain_scores.get(domain, 0) + (score * 2)
            
            # Technical focus scoring with co-occurrence
            technical_scores = {}
            for tech, keywords in self.technical_focus.items():
                score = 0
                for kw in keywords:
                    if kw in title_lower:
                        score += len(kw.split())
                technical_scores[tech] = score
            
            technical_cooccurrence_scores = self.check_cooccurrence_match(title_words, self.technical_cooccurrence)
            for tech, score in technical_cooccurrence_scores.items():
                technical_scores[tech] = technical_scores.get(tech, 0) + (score * 2)
            
            # Determine primary categories (only if score > 0)
            primary_method = max(method_scores, key=method_scores.get) if max(method_scores.values()) > 0 else 'General/Other'
            primary_task = max(task_scores, key=task_scores.get) if max(task_scores.values()) > 0 else 'General/Other'
            primary_domain = max(domain_scores, key=domain_scores.get) if max(domain_scores.values()) > 0 else 'General/Other'
            
            # Cultural Heritage relevance (more specific)
            ch_keywords = ['cultural heritage', 'digital humanities', 'historical', 'literary', 'art', 'music', 'heritage', 'cultural', 'manuscript', 'archival', 'medieval', 'ancient']
            ch_score = sum(1 for kw in ch_keywords if kw in title_lower)
            is_ch_relevant = ch_score > 0
            
            # Get all categories that scored > 0
            active_methods = [method for method, score in method_scores.items() if score > 0]
            active_tasks = [task for task, score in task_scores.items() if score > 0]
            active_domains = [domain for domain, score in domain_scores.items() if score > 0]
            active_technical = [tech for tech, score in technical_scores.items() if score > 0]
            
            results.append({
                'title': row['title'],
                'year': int(row['year']),
                'primary_method': primary_method,
                'primary_task': primary_task,
                'primary_domain': primary_domain,
                'ch_relevant': is_ch_relevant,
                'ch_score': ch_score,
                'active_methods': active_methods,
                'active_tasks': active_tasks,
                'active_domains': active_domains,
                'active_technical': active_technical,
                'method_scores': method_scores,
                'task_scores': task_scores,
                'domain_scores': domain_scores,
                'technical_scores': technical_scores
            })
        
        return pd.DataFrame(results)
    
    def generate_temporal_trends(self, categorized_df):
        """Generate detailed temporal trends analysis"""
        trends = {}
        
        # Method evolution over time
        method_by_year = defaultdict(lambda: defaultdict(int))
        task_by_year = defaultdict(lambda: defaultdict(int))
        domain_by_year = defaultdict(lambda: defaultdict(int))
        ch_by_year = defaultdict(int)
        
        for _, row in categorized_df.iterrows():
            year = row['year']
            method_by_year[year][row['primary_method']] += 1
            task_by_year[year][row['primary_task']] += 1
            domain_by_year[year][row['primary_domain']] += 1
            if row['ch_relevant']:
                ch_by_year[year] += 1
        
        trends['method_evolution'] = dict(method_by_year)
        trends['task_evolution'] = dict(task_by_year)
        trends['domain_evolution'] = dict(domain_by_year)
        trends['ch_evolution'] = dict(ch_by_year)
        
        return trends
    
    def generate_comprehensive_report(self):
        """Generate a comprehensive analysis report"""
        print("=" * 80)
        print("COMPREHENSIVE TREND ANALYSIS REPORT")
        print("Knowledge Graph Extraction in Cultural Heritage")
        print("=" * 80)
        
        # Basic categorization
        categorized_df = self.categorize_papers_advanced()
        trends = self.generate_temporal_trends(categorized_df)
        
        # 1. METHODOLOGICAL EVOLUTION
        print("\n1. METHODOLOGICAL EVOLUTION")
        print("-" * 50)
        
        method_counts = categorized_df['primary_method'].value_counts()
        print("Overall method distribution:")
        for method, count in method_counts.items():
            percentage = (count / len(categorized_df)) * 100
            print(f"  {method:<25}: {count:4d} papers ({percentage:5.1f}%)")
        
        # Recent trends (last 3 years)
        recent_years = sorted(categorized_df['year'].unique())[-3:]
        recent_papers = categorized_df[categorized_df['year'].isin(recent_years)]
        recent_methods = recent_papers['primary_method'].value_counts()
        
        print(f"\nRecent trends ({min(recent_years)}-{max(recent_years)}):")
        for method, count in recent_methods.head().items():
            percentage = (count / len(recent_papers)) * 100
            print(f"  {method:<25}: {count:4d} papers ({percentage:5.1f}%)")
        
        # 2. TASK FOCUS ANALYSIS
        print("\n\n2. TASK FOCUS ANALYSIS")
        print("-" * 50)
        
        task_counts = categorized_df['primary_task'].value_counts()
        print("Primary tasks addressed:")
        for task, count in task_counts.items():
            percentage = (count / len(categorized_df)) * 100
            print(f"  {task:<35}: {count:4d} papers ({percentage:5.1f}%)")
        
        # 3. DOMAIN ANALYSIS
        print("\n\n3. DOMAIN ANALYSIS")
        print("-" * 50)
        
        domain_counts = categorized_df['primary_domain'].value_counts()
        print("Primary domains addressed:")
        for domain, count in domain_counts.items():
            percentage = (count / len(categorized_df)) * 100
            print(f"  {domain:<30}: {count:4d} papers ({percentage:5.1f}%)")
        
        # Cultural Heritage Analysis
        ch_papers = categorized_df[categorized_df['ch_relevant']]
        total_ch = len(ch_papers)
        ch_percentage = (total_ch / len(categorized_df)) * 100
        
        print(f"\nCultural Heritage Analysis:")
        print(f"  Total CH-relevant papers: {total_ch} ({ch_percentage:.1f}%)")
        print(f"  General domain papers: {len(categorized_df) - total_ch} ({100-ch_percentage:.1f}%)")
        
        if total_ch > 0:
            print(f"\nCH papers by specific domain:")
            ch_domain_breakdown = ch_papers['primary_domain'].value_counts()
            for domain, count in ch_domain_breakdown.items():
                if 'heritage' in domain.lower() or 'humanities' in domain.lower() or 'historical' in domain.lower() or 'literary' in domain.lower():
                    print(f"  {domain:<30}: {count:4d} papers")
        
        # 4. TECHNICAL FOCUS ANALYSIS
        print("\n\n4. TECHNICAL CHARACTERISTICS")
        print("-" * 50)
        
        # Analyze technical focuses
        all_technical = defaultdict(int)
        for _, row in categorized_df.iterrows():
            for tech in row['active_technical']:
                all_technical[tech] += 1
        
        print("Most common technical focuses:")
        for tech, count in sorted(all_technical.items(), key=lambda x: x[1], reverse=True)[:10]:
            if count > 0:
                percentage = (count / len(categorized_df)) * 100
                print(f"  {tech:<25}: {count:4d} papers ({percentage:4.1f}%)")
        
        # 5. TEMPORAL EVOLUTION
        print("\n\n5. TEMPORAL EVOLUTION")
        print("-" * 50)
        
        yearly_totals = categorized_df['year'].value_counts().sort_index()
        print("Papers per year with domain breakdown:")
        for year, count in yearly_totals.items():
            ch_count = trends['ch_evolution'].get(year, 0)
            ch_pct = (ch_count / count) * 100 if count > 0 else 0
            print(f"  {year}: {count:4d} total, {ch_count:3d} CH ({ch_pct:4.1f}%)")
        
        # Method evolution
        print(f"\nMethodological evolution:")
        recent_years = sorted(yearly_totals.index)[-3:]
        for year in recent_years:
            year_papers = categorized_df[categorized_df['year'] == year]
            top_methods = year_papers['primary_method'].value_counts().head(3)
            methods_str = ", ".join([f"{method}({count})" for method, count in top_methods.items()])
            print(f"  {year}: {methods_str}")
        
        # 6. EMERGING PATTERNS
        print("\n\n6. EMERGING PATTERNS & INSIGHTS")
        print("-" * 50)
        
        # LLM adoption specifically
        llm_papers = categorized_df[categorized_df['primary_method'] == 'Large Language Models']
        if len(llm_papers) > 0:
            llm_by_year = llm_papers['year'].value_counts().sort_index()
            print(f"Large Language Model adoption:")
            for year, count in llm_by_year.items():
                print(f"  {year}: {count} papers")
        
        # Most active combinations
        print(f"\nMost common method-task combinations:")
        method_task_combos = categorized_df.groupby(['primary_method', 'primary_task']).size().sort_values(ascending=False)
        for (method, task), count in method_task_combos.head(5).items():
            if count > 1:  # Only show combinations that appear multiple times
                print(f"  {method} + {task}: {count} papers")
        
        # 7. RECOMMENDATIONS FOR SURVEY
        print("\n\n7. IMPLICATIONS FOR YOUR SURVEY")
        print("-" * 50)
        
        recent_ch = ch_papers[ch_papers['year'].isin(recent_years)]
        if len(recent_ch) > 0:
            print("Recent methodological trends in CH domain:")
            recent_ch_methods = recent_ch['primary_method'].value_counts()
            for method, count in recent_ch_methods.items():
                print(f"  {method}: {count} papers")
            
            print(f"\nRecent task trends in CH domain:")
            recent_ch_tasks = recent_ch['primary_task'].value_counts()
            for task, count in recent_ch_tasks.head(3).items():
                print(f"  {task}: {count} papers")
        
        print(f"\nKey quantitative findings:")
        print(f"- {ch_percentage:.1f}% of all KG papers address CH domains")
        print(f"- {len(recent_papers)} papers published in last 3 years")
        if len(llm_papers) > 0:
            recent_llm = len(llm_papers[llm_papers['year'].isin(recent_years)])
            print(f"- {recent_llm} recent papers use LLMs")
        print(f"- Top CH method: {ch_papers['primary_method'].mode().iloc[0] if len(ch_papers) > 0 else 'N/A'}")
        print(f"- Top CH task: {ch_papers['primary_task'].mode().iloc[0] if len(ch_papers) > 0 else 'N/A'}")
        
        return categorized_df, trends
    
    def create_visualizations(self, categorized_df, trends):
        """Create visualizations for the report"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. Method evolution over time
        method_data = []
        years = sorted(trends['method_evolution'].keys())
        methods = ['Rule-based', 'Traditional ML', 'Deep Learning', 'Transformer', 'Large Language Models']
        
        for year in years:
            year_data = trends['method_evolution'][year]
            for method in methods:
                method_data.append({
                    'Year': year,
                    'Method': method,
                    'Count': year_data.get(method, 0)
                })
        
        method_df = pd.DataFrame(method_data)
        method_pivot = method_df.pivot(index='Year', columns='Method', values='Count').fillna(0)
        
        method_pivot.plot(kind='line', ax=axes[0,0], marker='o')
        axes[0,0].set_title('Methodological Evolution Over Time')
        axes[0,0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        
        # 2. Task distribution
        task_counts = categorized_df['primary_task'].value_counts()
        axes[0,1].pie(task_counts.values, labels=task_counts.index, autopct='%1.1f%%')
        axes[0,1].set_title('Task Distribution')
        
        # 3. CH vs General papers over time
        ch_over_time = []
        for year in years:
            total = categorized_df[categorized_df['year'] == year].shape[0]
            ch_count = trends['ch_evolution'].get(year, 0)
            ch_over_time.append({
                'Year': year,
                'CH Papers': ch_count,
                'General Papers': total - ch_count
            })
        
        ch_df = pd.DataFrame(ch_over_time)
        ch_df.set_index('Year')[['CH Papers', 'General Papers']].plot(kind='bar', ax=axes[1,0], stacked=True)
        axes[1,0].set_title('CH vs General Papers by Year')
        axes[1,0].tick_params(axis='x', rotation=45)
        
        # 4. Method distribution in CH papers
        ch_papers = categorized_df[categorized_df['ch_relevant']]
        if len(ch_papers) > 0:
            ch_methods = ch_papers['primary_method'].value_counts()
            axes[1,1].bar(range(len(ch_methods)), ch_methods.values)
            axes[1,1].set_xticks(range(len(ch_methods)))
            axes[1,1].set_xticklabels(ch_methods.index, rotation=45, ha='right')
            axes[1,1].set_title('Methods in CH Papers')
        
        plt.tight_layout()
        plt.savefig('trend_analysis_report.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig
    
    def analyze_uncategorized_papers(self, categorized_df):
        """Analyze papers that couldn't be categorized properly"""
        print("\n\n8. UNCATEGORIZED PAPERS ANALYSIS")
        print("-" * 50)
        
        # Find papers with 'General/Other' classifications
        general_methods = categorized_df[categorized_df['primary_method'] == 'General/Other']
        general_tasks = categorized_df[categorized_df['primary_task'] == 'General/Other']
        general_domains = categorized_df[categorized_df['primary_domain'] == 'General/Other']
        
        print(f"Papers with general/other classifications:")
        print(f"  Methods: {len(general_methods)} ({len(general_methods)/len(categorized_df)*100:.1f}%)")
        print(f"  Tasks: {len(general_tasks)} ({len(general_tasks)/len(categorized_df)*100:.1f}%)")
        print(f"  Domains: {len(general_domains)} ({len(general_domains)/len(categorized_df)*100:.1f}%)")
        
        # Show sample uncategorized titles for manual review
        if len(general_methods) > 0:
            print(f"\nSample titles with general methods (first 5):")
            for title in general_methods['title'].head().values:
                print(f"  - {title}")
        
        if len(general_tasks) > 0:
            print(f"\nSample titles with general tasks (first 5):")
            for title in general_tasks['title'].head().values:
                print(f"  - {title}")
        
        return {
            'general_methods': len(general_methods),
            'general_tasks': len(general_tasks),
            'general_domains': len(general_domains)
        }
    
    def create_latex_tables(self, categorized_df, trends):
        """Generate LaTeX tables for academic papers"""
        print("\n\n9. LATEX TABLES FOR PUBLICATION")
        print("-" * 50)
        
        # Table 1: Method distribution
        print("\nTable 1: Methodological Approach Distribution")
        print("\\begin{table}[h]")
        print("\\centering")
        print("\\caption{Distribution of Methodological Approaches in Knowledge Graph Extraction Literature}")
        print("\\begin{tabular}{|l|c|c|}")
        print("\\hline")
        print("\\textbf{Method} & \\textbf{Count} & \\textbf{Percentage} \\\\")
        print("\\hline")
        
        method_counts = categorized_df['primary_method'].value_counts()
        for method, count in method_counts.items():
            percentage = (count / len(categorized_df)) * 100
            method_clean = method.replace('&', '\\&')
            print(f"{method_clean} & {count} & {percentage:.1f}\\% \\\\")
        
        print("\\hline")
        print("\\end{tabular}")
        print("\\end{table}")
        
        # Table 2: Task distribution
        print("\nTable 2: Task Distribution")
        print("\\begin{table}[h]")
        print("\\centering")
        print("\\caption{Distribution of Tasks Addressed in Knowledge Graph Extraction Literature}")
        print("\\begin{tabular}{|l|c|c|}")
        print("\\hline")
        print("\\textbf{Task} & \\textbf{Count} & \\textbf{Percentage} \\\\")
        print("\\hline")
        
        task_counts = categorized_df['primary_task'].value_counts()
        for task, count in task_counts.items():
            percentage = (count / len(categorized_df)) * 100
            task_clean = task.replace('&', '\\&')
            print(f"{task_clean} & {count} & {percentage:.1f}\\% \\\\")
        
        print("\\hline")
        print("\\end{tabular}")
        print("\\end{table}")
        
        # Table 3: Cultural Heritage vs General comparison
        ch_papers = categorized_df[categorized_df['ch_relevant']]
        general_papers = categorized_df[~categorized_df['ch_relevant']]
        
        print("\nTable 3: Cultural Heritage vs General Domain Comparison")
        print("\\begin{table}[h]")
        print("\\centering")
        print("\\caption{Comparison of Cultural Heritage and General Domain Papers}")
        print("\\begin{tabular}{|l|c|c|c|c|}")
        print("\\hline")
        print("\\textbf{Category} & \\textbf{CH Count} & \\textbf{CH \\%} & \\textbf{General Count} & \\textbf{General \\%} \\\\")
        print("\\hline")
        
        # Top methods comparison
        ch_methods = ch_papers['primary_method'].value_counts()
        general_methods = general_papers['primary_method'].value_counts()
        
        all_methods = set(ch_methods.index) | set(general_methods.index)
        for method in sorted(all_methods):
            ch_count = ch_methods.get(method, 0)
            gen_count = general_methods.get(method, 0)
            ch_pct = (ch_count / len(ch_papers)) * 100 if len(ch_papers) > 0 else 0
            gen_pct = (gen_count / len(general_papers)) * 100 if len(general_papers) > 0 else 0
            method_clean = method.replace('&', '\\&')
            print(f"{method_clean} & {ch_count} & {ch_pct:.1f} & {gen_count} & {gen_pct:.1f} \\\\")
        
        print("\\hline")
        print("\\end{tabular}")
        print("\\end{table}")
    
    def generate_insights_for_survey(self, categorized_df, trends):
        """Generate specific insights and recommendations for survey writing"""
        print("\n\n10. SURVEY WRITING INSIGHTS & RECOMMENDATIONS")
        print("-" * 50)
        
        insights = {}
        
        # Key statistics
        total_papers = len(categorized_df)
        ch_papers = categorized_df[categorized_df['ch_relevant']]
        ch_percentage = (len(ch_papers) / total_papers) * 100
        
        insights['key_statistics'] = {
            'total_papers': total_papers,
            'ch_papers': len(ch_papers),
            'ch_percentage': ch_percentage,
            'year_range': f"{categorized_df['year'].min():.0f}-{categorized_df['year'].max():.0f}",
            'peak_years': categorized_df['year'].value_counts().head(3).to_dict()
        }
        
        # Methodological trends
        method_trends = categorized_df['primary_method'].value_counts()
        recent_years = sorted(categorized_df['year'].unique())[-3:]
        recent_papers = categorized_df[categorized_df['year'].isin(recent_years)]
        recent_methods = recent_papers['primary_method'].value_counts()
        
        insights['methodological_trends'] = {
            'overall_top_methods': method_trends.head().to_dict(),
            'recent_top_methods': recent_methods.head().to_dict(),
            'llm_adoption': len(categorized_df[categorized_df['primary_method'] == 'Large Language Models']),
            'transformer_adoption': len(categorized_df[categorized_df['primary_method'] == 'Transformer'])
        }
        
        # Cultural Heritage specific insights
        if len(ch_papers) > 0:
            ch_methods = ch_papers['primary_method'].value_counts()
            ch_tasks = ch_papers['primary_task'].value_counts()
            ch_recent = ch_papers[ch_papers['year'].isin(recent_years)]
            
            insights['cultural_heritage_insights'] = {
                'top_ch_methods': ch_methods.head().to_dict(),
                'top_ch_tasks': ch_tasks.head().to_dict(),
                'recent_ch_papers': len(ch_recent),
                'ch_method_diversity': len(ch_methods[ch_methods > 0]),
                'dominant_ch_method': ch_methods.index[0] if len(ch_methods) > 0 else 'None'
            }
        
        # Research gaps and opportunities
        task_counts = categorized_df['primary_task'].value_counts()
        underrepresented_tasks = task_counts[task_counts < (total_papers * 0.05)]  # Less than 5%
        
        insights['research_opportunities'] = {
            'underrepresented_tasks': underrepresented_tasks.to_dict(),
            'general_method_papers': len(categorized_df[categorized_df['primary_method'] == 'General/Other']),
            'general_task_papers': len(categorized_df[categorized_df['primary_task'] == 'General/Other']),
            'hybrid_approaches': len(categorized_df[categorized_df['primary_method'] == 'Hybrid'])
        }
        
        # Print formatted insights
        print("KEY FINDINGS FOR YOUR SURVEY:")
        print(f"• Dataset covers {insights['key_statistics']['year_range']} with {total_papers} papers")
        print(f"• {ch_percentage:.1f}% specifically address cultural heritage domains")
        print(f"• Most common approach: {method_trends.index[0]} ({method_trends.iloc[0]} papers)")
        print(f"• LLM adoption: {insights['methodological_trends']['llm_adoption']} papers")
        
        if len(ch_papers) > 0:
            print(f"• CH papers favor: {ch_methods.index[0]} ({ch_methods.iloc[0]} papers)")
            print(f"• CH research focuses on: {ch_tasks.index[0]} ({ch_tasks.iloc[0]} papers)")
        
        print(f"\nRESEARCH GAPS TO HIGHLIGHT:")
        for task, count in underrepresented_tasks.items():
            print(f"• {task}: only {count} papers ({count/total_papers*100:.1f}%)")
        
        print(f"\nSURVEY STRUCTURE RECOMMENDATIONS:")
        print(f"• Focus on {method_trends.index[0]} and {method_trends.index[1]} as main approaches")
        print(f"• Dedicate section to recent LLM/Transformer adoption ({insights['methodological_trends']['llm_adoption']} + {insights['methodological_trends']['transformer_adoption']} papers)")
        print(f"• Include CH-specific section (sufficient papers: {len(ch_papers)})")
        print(f"• Address evaluation challenges ({task_counts.get('Evaluation', 0)} papers mention this)")
        
        return insights

# Usage
def run_comprehensive_analysis(csv_path):
    """Run the complete analysis"""
    try:
        df = pd.read_csv(csv_path)
        reporter = ComprehensiveTrendReporter(df)
        categorized_df, trends = reporter.generate_comprehensive_report()
        
        # Additional analyses
        reporter.analyze_uncategorized_papers(categorized_df)
        reporter.create_latex_tables(categorized_df, trends)
        insights = reporter.generate_insights_for_survey(categorized_df, trends)
        
        # Save detailed results
        categorized_df.to_csv('detailed_categorization.csv', index=False)
        
        # Save summary statistics
        summary_stats = {
            'total_papers': len(categorized_df),
            'year_range': f"{categorized_df['year'].min():.0f}-{categorized_df['year'].max():.0f}",
            'ch_percentage': (len(categorized_df[categorized_df['ch_relevant']]) / len(categorized_df)) * 100,
            'top_methods': categorized_df['primary_method'].value_counts().head().to_dict(),
            'top_tasks': categorized_df['primary_task'].value_counts().head().to_dict(),
            'top_domains': categorized_df['primary_domain'].value_counts().head().to_dict()
        }
        
        with open('summary_statistics.txt', 'w') as f:
            f.write("KNOWLEDGE GRAPH EXTRACTION LITERATURE ANALYSIS\n")
            f.write("=" * 50 + "\n\n")
            for key, value in summary_stats.items():
                f.write(f"{key}: {value}\n")
        
        # Create visualizations
        fig = reporter.create_visualizations(categorized_df, trends)
        
        print(f"\n\nAnalysis complete!")
        print(f"- Detailed results saved to 'detailed_categorization.csv'")
        print(f"- Summary statistics saved to 'summary_statistics.txt'")
        print(f"- Visualizations saved to 'trend_analysis_report.png'")
        print(f"- LaTeX tables generated in console output")
        
        return categorized_df, trends, reporter, insights
        
    except Exception as e:
        print(f"Error: {e}")
        return None, None, None, None

def test_enhanced_matching():
    """Test function to demonstrate enhanced co-occurrence matching"""
    print("TESTING ENHANCED CO-OCCURRENCE MATCHING")
    print("=" * 50)
    
    # Test cases
    test_titles = [
        "Knowledge Graph Embedding using Neural Networks",
        "Extracting Facts from Scientific Documents",
        "Document Retrieval using Deep Learning Techniques",
        "Real Time Processing of Social Media Data",
        "Multi Modal Learning for Visual Question Answering", 
        "Few Shot Entity Classification in Biomedical Texts",
        "Large Scale Graph Construction from Scientific Literature",
        "Explainable AI for Medical Diagnosis Systems"
    ]
    
    # Create a minimal dataframe for testing
    import pandas as pd
    test_df = pd.DataFrame({
        'title': test_titles,
        'publication_date': ['2023'] * len(test_titles)
    })
    
    # Initialize reporter
    reporter = ComprehensiveTrendReporter(test_df)
    
    # Test the enhanced categorization
    print("\nDemonstrating enhanced matching capabilities:")
    print("-" * 50)
    
    for title in test_titles:
        title_lower = title.lower()
        title_words = set(title_lower.split())
        
        print(f"\nTitle: '{title}'")
        print(f"Words: {sorted(title_words)}")
        
        # Test method co-occurrence
        method_cooccurrence = reporter.check_cooccurrence_match(title_words, reporter.method_cooccurrence)
        if method_cooccurrence:
            print(f"Method co-occurrences: {method_cooccurrence}")
        
        # Test task co-occurrence  
        task_cooccurrence = reporter.check_cooccurrence_match(title_words, reporter.task_cooccurrence)
        if task_cooccurrence:
            print(f"Task co-occurrences: {task_cooccurrence}")
            
        # Test domain co-occurrence
        domain_cooccurrence = reporter.check_cooccurrence_match(title_words, reporter.domain_cooccurrence)
        if domain_cooccurrence:
            print(f"Domain co-occurrences: {domain_cooccurrence}")
            
        # Test technical co-occurrence
        tech_cooccurrence = reporter.check_cooccurrence_match(title_words, reporter.technical_cooccurrence)
        if tech_cooccurrence:
            print(f"Technical co-occurrences: {tech_cooccurrence}")
    
    # Run full categorization
    print("\n" + "=" * 50)
    print("FULL CATEGORIZATION RESULTS")
    print("=" * 50)
    
    categorized = reporter.categorize_papers_advanced()
    for idx, row in categorized.iterrows():
        print(f"\nTitle: {row['title']}")
        print(f"Method: {row['primary_method']}")
        print(f"Task: {row['primary_task']}")  
        print(f"Domain: {row['primary_domain']}")
        if row['active_technical']:
            print(f"Technical: {row['active_technical']}")
    
    return categorized

# Example usage
if __name__ == "__main__":
    # Replace with your CSV path
    csv_path = "pruned.csv"
    categorized_df, trends, reporter, insights = run_comprehensive_analysis(csv_path)