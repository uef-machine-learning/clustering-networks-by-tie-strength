# -*- coding: utf-8 -*-
"""
Visualize cluster distributions across regions as stacked bar charts.

This script:
1. Loads clustered data (output from clustering.py).
2. Computes the percentage of users in each cluster per region.
3. Plots results as stacked bar charts with annotated percentages.

Requires:
- pandas, matplotlib

Input:
- CSV file located at: data/df_filtered_clustered_<k>.csv
"""

import pandas as pd
import matplotlib.pyplot as plt

# --- Configuration ---
locs = ['uk', 'au', 'us', 'nordic']
labels = {'uk': 'UK', 'au': 'AU', 'us': 'US', 'nordic': 'Nordic'}
k = 4   # Number of clusters (must match clustering step in clustering.py)

# --- Load clustered dataset ---
df = pd.read_csv(f"data/df_filtered_clustered_{k}.csv")

# Rename columns for clarity
columns_new_name = {
    'userids': 'ids',
    'interactions': 'IS',
    'interactions_p': 'RIS',
    'social_similarities': 'SS',
    'outliers': 'OUT'
}
df.rename(columns=columns_new_name, inplace=True)

# --- Compute cluster counts and percentages ---
cluster_counts = df.groupby(['country', 'label']).size().unstack(fill_value=0)
cluster_counts = cluster_counts.reindex(locs)  # ensure consistent region order

cluster_percentages = cluster_counts.div(cluster_counts.sum(axis=1), axis=0) * 100
cluster_percentages = cluster_percentages.round(1)

# --- Plot stacked bar chart ---
font_size = 24
plt.rcParams.update({'font.size': font_size})
fig, ax = plt.subplots(figsize=(13, 8))

cluster_percentages.plot(
    kind='bar',
    ax=ax,
    color=['#4daf4a', '#a2c4a2', '#ea9999', '#e41a1c'],  # color scheme for 4 clusters
    width=0.8,
    stacked=True
)

ax.set_xlabel('Location')
ax.set_ylabel('Percentage')
ax.set_xticklabels([labels.get(x, x) for x in cluster_counts.index], rotation=0)

# Customize legend (reversed order for readability)
handles, labels_ = ax.get_legend_handles_labels()
custom_labels = ['weak', 'moderate-weak', 'moderate-strong', 'strong']
ax.legend(handles[::-1], custom_labels[::-1], loc='upper left', bbox_to_anchor=(1, 1))

plt.grid(axis='y', linestyle='--', color='gray')

# Annotate stacked bars with percentages
for bar_group in ax.containers:  
    for bar in bar_group:  
        height = bar.get_height()
        if height > 0:  
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_y() + height / 2,
                f'{height:.1f}%',
                ha='center', va='center',
                fontsize=font_size, color='black', fontweight='bold'
            )

plt.tight_layout()
plt.show()
