# -*- coding: utf-8 -*-
"""
Clustering validation using multiple metrics.

This script evaluates the quality of k-means clustering on interaction measures
using different values of k. It computes and compares three clustering metrics:

- Silhouette Score: Measures how similar points are within their cluster compared
  to other clusters (-1 to 1, higher is better).
- Calinski-Harabasz Score: Ratio of between-cluster dispersion to within-cluster 
  dispersion (higher is better).
- WB-index: Weighted ratio of within- to between-cluster variance (lower is better).

Steps:
1. Clean and filter the dataset.
2. Rescale and normalize measures.
3. Run k-means for k = 2..6.
4. Compute and print metrics for each k.
5. Plot metric trends across k values.

Requires:
- util.py functions: filtering_mad, normalizing
- pandas, numpy, scikit-learn, matplotlib

Input:
- CSV file located at: data/df.csv

"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, calinski_harabasz_score
import matplotlib.pyplot as plt
from util import filtering_mad, normalizing

np.random.seed(42)

# --- Helper: rescale OUT measure before normalization ---
def rescale_out(group):
    return group.max() + group.min() - group

# --- Parameters ---
ks = [2, 3, 4, 5, 6]   # range of cluster sizes to test
two_t_itr = 2          # MAD threshold

sil_scores, ch_scores, wb_scores = [], [], []

# --- Load and preprocess dataset ---
df = pd.read_csv('data/df.csv')

# Keep only valid rows
df_cleaned = df[
    (df['outliers'] != 100) &
    (df['interactions'] != 0) &
    (df['interactions_p'] != 0) &
    (df['social_similarities'] != 0)
]

columns = ['interactions', 'interactions_p', 'social_similarities', 'outliers']

# Filter outliers (MAD)
df_filtered = filtering_mad(df_cleaned, columns, two_t_itr)

# Rescale OUT before normalization
df_filtered['outliers'] = df_filtered.groupby('country')['outliers'].transform(rescale_out)

# Z-score normalization
df_filtered_norm = normalizing(columns, df_filtered)
X = df_filtered_norm.values

# --- Evaluate clustering for different k ---
for k in ks:
    kmeans = KMeans(n_clusters=k, max_iter=1000, n_init=30, random_state=42)
    kmeans.fit(X)
    labels = kmeans.labels_

    # Compute WB-index
    X_mean = np.mean(X, axis=0)
    sst = np.sum((X - X_mean) ** 2)   # total sum of squares
    ssw = kmeans.inertia_             # within-cluster sum of squares
    ssb = sst - ssw                   # between-cluster sum of squares
    wb_index = (k * ssw) / ssb if ssb != 0 else np.inf

    # Append scores
    sil_scores.append(silhouette_score(X, labels))
    ch_scores.append(calinski_harabasz_score(X, labels))
    wb_scores.append(wb_index)

    # Print results
    print(f"k={k}")
    print(f"Silhouette Score: {sil_scores[-1]:.4f}")
    print(f"Calinski-Harabasz Score: {ch_scores[-1]:.2f}")
    print(f"WB-index: {wb_scores[-1]:.4f}\n")

# --- Plot scores ---
fig, axes = plt.subplots(1, 3, figsize=(22, 5))

scores = [sil_scores, ch_scores, wb_scores]
ylabels = ['Silhouette Score', 'CH Score', 'WB-index']

fontsize = 24
for ax, score, ylabel in zip(axes, scores, ylabels):
    ax.plot(ks, score, marker='o', markersize=10, linewidth=3)
    ax.set_xlabel('Number of clusters (k)', fontsize=fontsize, fontweight='bold')
    ax.set_ylabel(ylabel, fontsize=fontsize, fontweight='bold')
    ax.tick_params(axis='both', labelsize=20)
    ax.grid(True)

plt.tight_layout()
plt.subplots_adjust(wspace=0.3)
plt.show()
