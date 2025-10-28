import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sentence_transformers import SentenceTransformer
from sklearn.cluster import AgglomerativeClustering
from sklearn.manifold import TSNE

# 1. Load CSV
df = pd.read_csv("title_date_only.csv")  # columns: title, publication_date
df['publication_date'] = pd.to_datetime(df['publication_date'])

# 2. Embed
model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(df['title'], show_progress_bar=True)

# 3. Cluster
clustering_model = AgglomerativeClustering(
    n_clusters=None,
    distance_threshold=0.3,
    metric='cosine',
    linkage='average'
)
df['cluster'] = clustering_model.fit_predict(embeddings)

# 4. Dimensionality reduction for Y-axis (semantic space)
tsne = TSNE(n_components=1, random_state=42, perplexity=30, metric='cosine')
df['y_coord'] = tsne.fit_transform(embeddings)

# 5. Plot
plt.figure(figsize=(12, 6))
sns.scatterplot(
    data=df,
    x='publication_date',
    y='y_coord',
    hue='cluster',
    palette='tab20',
    s=60,
    alpha=0.8
)

plt.title("Paper Clusters Over Time", fontsize=16)
plt.xlabel("Publication Date")
plt.ylabel("Semantic Space (t-SNE 1D)")
plt.legend(title="Cluster", bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.show()
