# -*- coding: utf-8 -*-
"""
Outlier removal, normalization, and clustering of Twitter interaction measures.

This script:
1. Cleans the dataset by removing invalid datapoints.
2. Filters outliers using Median Absolute Deviation (MAD).
3. Rescales and normalizes measures (per location).
4. Applies KMeans clustering.
5. Prints summary tables with descriptive statistics and clustering results.

Requires:
- util.py functions: filtering_std, filtering_iqr, filtering_mad, normalizing
- pandas, numpy, scikit-learn

Input:
- CSV file located at: data/df.csv
  Must contain: interactions, interactions_p, social_similarities, outliers, country, userids
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from util import filtering_std, filtering_iqr, filtering_mad, normalizing

np.random.seed(42)

# --- Helper function ---
def rescale_out(group):
    """Invert OUT measure before normalization to maintain consistency."""
    return group.max() + group.min() - group

# --- Configuration ---
table3 = True   # Print mean values after cleaning/filtering
table4 = True   # Print cluster centroids and counts
table5 = True   # Print cluster counts per country
save = False    # Save clustered dataset to CSV
k = 4           # Number of clusters
two_t_itr = 2   # Threshold for MAD filtering

# --- Load dataset (fixed path) ---
df = pd.read_csv('data/df.csv')

# Clean dataset: remove invalid entries
df_cleaned = df[
    (df['outliers'] != 100) &
    (df['interactions'] != 0) &
    (df['interactions_p'] != 0) &
    (df['social_similarities'] != 0)
]

# Columns used for filtering and clustering
columns = ['interactions', 'interactions_p', 'social_similarities', 'outliers']

# --- Filtering (MAD method) ---
df_filtered = filtering_mad(df_cleaned, columns, two_t_itr)

# --- Report for Table 3 (avg values per country before normalization) ---
if table3:
    print("\nAverage values after cleaning and filtering (not rescaled/normalized):")
    countries = ['uk', 'au', 'us', 'nordic']
    country_labels = {'au': 'AU', 'uk': 'UK', 'us': 'US', 'nordic': 'NORDIC'}
    print(f"{'Country':<8} | {'IS':>6} | {'RIS':>6} | {'SS':>6} | {'OUT':>6}")
    print("-" * 42)
    for country in countries:
        df_country = df_filtered[df_filtered['country'] == country]
        is_mean  = round(df_country['interactions'].mean(), 2)
        ris_mean = round(df_country['interactions_p'].mean(), 2)
        ss_mean  = round(df_country['social_similarities'].mean(), 2)
        out_mean = round(df_country['outliers'].mean(), 2)
        print(f"{country_labels[country]:<8} | {is_mean:>6.2f} | {ris_mean:>6.2f} | {ss_mean:>6.2f} | {out_mean:>6.2f}")
    print("\n")

# --- Rescale OUT and normalize ---
df_filtered['outliers'] = df_filtered.groupby('country')['outliers'].transform(rescale_out)
df_filtered_norm = normalizing(columns, df_filtered)

# --- KMeans Clustering ---
kmeans = KMeans(n_clusters=k, max_iter=1000, n_init=30, random_state=42)
kmeans.fit(df_filtered_norm)

labels = kmeans.labels_
centroids = kmeans.cluster_centers_

# Reorder cluster labels by centroid sum
centroid_sums = np.sum(centroids, axis=1)
sorted_indices = np.argsort(centroid_sums)
new_labels_mapping = {sorted_indices[i]: i for i in range(len(sorted_indices))}
new_labels = np.array([new_labels_mapping[label] for label in labels])

# Add cluster labels to dataframe
df_filtered_norm['country'] = df['country']
df_filtered_norm['userids'] = df['userids']
df_filtered_norm['label'] = new_labels

# --- Report for Table 4 (cluster centroids + counts) ---
if table4:
    reordered_centroids = centroids[sorted_indices]
    label_counts = pd.Series(new_labels).value_counts().sort_index()
    centroid_df = pd.DataFrame(
        np.round(reordered_centroids, 2),
        columns=columns,
        index=[f'Cluster {i}' for i in range(k)]
    )
    centroid_df['count'] = label_counts.values
    print("\nCluster centroids (normalized values) and cluster sizes:")
    print(centroid_df)

# --- Report for Table 5 (cluster distribution per country) ---
if table5:
    label_counts_table = pd.crosstab(df_filtered_norm['country'], df_filtered_norm['label'])
    label_counts_table['Total'] = label_counts_table.sum(axis=1)
    print("\nCluster Counts per Country with Totals:")
    print(label_counts_table)

# --- Save clustered data ---
if save:
    df_filtered_norm.to_csv(f'data/df_filtered_clustered_{k}.csv', index=False)
