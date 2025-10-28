import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re
from datetime import datetime

df = pd.read_csv('title_date_only.csv')

class PaperTrendAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
        self.df['publication_date'] = pd.to_datetime(self.df['publication_date'])
        self.df['year'] = self.df['publication_date'].dt.year
        self.prepare_text()
    
    def prepare_text(self):
        """Clean and prepare titles for analysis"""
        # Convert to lowercase and clean
        self.df['title_clean'] = self.df['title'].str.lower()
        # Remove special characters but keep important ones
        self.df['title_clean'] = self.df['title_clean'].str.replace(r'[^\w\s\-]', ' ', regex=True)
        # Normalize whitespace
        self.df['title_clean'] = self.df['title_clean'].str.replace(r'\s+', ' ', regex=True).str.strip()
    
    def extract_keywords(self, n_features=100):
        """Extract key terms using TF-IDF"""
        vectorizer = TfidfVectorizer(
            max_features=n_features,
            stop_words='english',
            ngram_range=(1, 3),  # Include bigrams and trigrams
            min_df=2  # Must appear in at least 2 documents
        )
        
        tfidf_matrix = vectorizer.fit_transform(self.df['title_clean'])
        feature_names = vectorizer.get_feature_names_out()
        
        # Get top terms by average TF-IDF score
        mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)
        top_indices = np.argsort(mean_scores)[::-1][:20]
        
        print("Top 20 terms by TF-IDF:")
        for i, idx in enumerate(top_indices):
            print(f"{i+1:2d}. {feature_names[idx]:<25} ({mean_scores[idx]:.3f})")
        
        return vectorizer, tfidf_matrix, feature_names
    
    def topic_modeling(self, n_topics=8):
        """Discover topics using LDA"""
        vectorizer = TfidfVectorizer(
            max_features=200,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2
        )
        
        tfidf_matrix = vectorizer.fit_transform(self.df['title_clean'])
        feature_names = vectorizer.get_feature_names_out()
        
        # LDA Topic Modeling
        lda = LatentDirichletAllocation(
            n_components=n_topics,
            random_state=42,
            max_iter=100
        )
        
        lda.fit(tfidf_matrix)
        
        # Extract topics
        topics = []
        for topic_idx, topic in enumerate(lda.components_):
            top_words_idx = topic.argsort()[-10:][::-1]
            top_words = [feature_names[i] for i in top_words_idx]
            topics.append({
                'topic_id': topic_idx,
                'words': top_words,
                'weights': topic[top_words_idx]
            })
        
        print(f"\nDiscovered {n_topics} topics:")
        for topic in topics:
            print(f"Topic {topic['topic_id']}: {', '.join(topic['words'][:5])}")
        
        return topics, lda, vectorizer
    
    def temporal_analysis(self):
        """Analyze trends over time"""
        # Year-wise publication count
        yearly_counts = self.df['year'].value_counts().sort_index()
        
        print("\nYearly publication counts:")
        for year, count in yearly_counts.items():
            print(f"{year}: {count} papers")
        
        # Extract key method terms for temporal analysis
        method_terms = [
            'llm', 'large language model', 'transformer', 'bert', 'gpt',
            'neural', 'deep learning', 'machine learning', 'rule based',
            'extraction', 'generation', 'graph', 'knowledge graph',
            'rdf', 'semantic', 'ontology', 'linking'
        ]
        
        # Track mention of key terms by year
        term_trends = {}
        for term in method_terms:
            term_trends[term] = []
            for year in sorted(yearly_counts.index):
                year_papers = self.df[self.df['year'] == year]['title_clean']
                mentions = sum(year_papers.str.contains(term, case=False))
                term_trends[term].append((year, mentions))
        
        return yearly_counts, term_trends
    
    def cultural_heritage_focus(self):
        """Identify CH-specific patterns"""
        ch_terms = [
            'cultural heritage', 'digital humanities', 'humanities',
            'heritage', 'historical', 'archive', 'museum', 'library',
            'cultural', 'literary', 'biographical', 'art', 'music'
        ]
        
        ch_papers = []
        for _, row in self.df.iterrows():
            title_lower = row['title_clean']
            ch_score = sum(1 for term in ch_terms if term in title_lower)
            if ch_score > 0:
                ch_papers.append({
                    'title': row['title'],
                    'year': row['year'],
                    'ch_score': ch_score,
                    'matching_terms': [term for term in ch_terms if term in title_lower]
                })
        
        print(f"\nCultural Heritage papers: {len(ch_papers)}")
        if ch_papers:
            ch_df = pd.DataFrame(ch_papers)
            print("CH papers by year:")
            print(ch_df['year'].value_counts().sort_index())
        
        return ch_papers

# Example usage
analyzer = PaperTrendAnalyzer(df)
vectorizer, tfidf_matrix, feature_names = analyzer.extract_keywords()
topics, lda_model, topic_vectorizer = analyzer.topic_modeling()
yearly_counts, term_trends = analyzer.temporal_analysis()
ch_papers = analyzer.cultural_heritage_focus()