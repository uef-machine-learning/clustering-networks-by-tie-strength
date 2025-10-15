# -*- coding: utf-8 -*-
"""
Cluster vs. Gender by Country – Stacked Bar Chart.

This script visualizes the distribution of male and female users within
each tie-strength cluster across countries. Results are plotted as stacked
bar charts with annotated percentages.

Steps:
1. Load clustered dataset and gender labels.
2. Merge gender data with cluster assignments.
3. Filter to valid entries (male/female, AU/UK/US only).
4. Compute gender percentages within each cluster-country group.
5. Plot stacked bar charts with percentages annotated.

Requires:
- pandas, numpy, matplotlib
- Clustered CSV from clustering.py
- Gender labels CSV

Input:
- data/df_filtered_clustered_<k>.csv
- data/gender.csv
"""

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# --- Parameters ---
table6 = False   # If True, print detailed gender distribution tables
k = 4            # Number of clusters (must match clustering script)

# --- Load data ---
df = pd.read_csv(f"data/df_filtered_clustered_{k}.csv")
gender = pd.read_csv("data/gender.csv")

# --- Preprocess gender data ---
gender['twitter_id'] = gender['twitter_id'].astype('int64')
gender = gender[gender['twitter_id'].isin(df['userids'])]
gender = gender.drop_duplicates(subset='twitter_id', keep='first')

# Merge gender info into clustering dataframe
df = df.merge(
    gender[['twitter_id', 'combined_predicted_gender']],
    how='left',
    left_on='userids',
    right_on='twitter_id'
)
df.drop(columns='twitter_id', inplace=True)
df = df.rename(columns={'combined_predicted_gender': 'gender'})

# --- Filter dataset ---
df = df.dropna(subset=['gender'])
df = df[df['gender'].isin(['m', 'f', 'u', 'nb'])]
df = df[df['country'].isin(['au', 'uk', 'us'])]

# Map to readable gender labels
df['gender'] = df['gender'].replace({
    'f': 'Female', 'm': 'Male', 'u': 'Uncategorized', 'nb': 'Non-binary'
})

# Only keep Male/Female
df = df[df['gender'].isin(['Male', 'Female'])]

# --- Define mappings ---
label_names = {0: 'Weak', 1: 'M.-Weak', 2: 'M.-Strong', 3: 'Strong'}
countries_order = ['uk', 'au', 'us']
labels_order = [label_names[i] for i in [0, 1, 2, 3]]
genders_order = ['Female', 'Male']  # stack order

# Map numeric cluster labels to text
df['label_name'] = df['label'].map(label_names)

# --- Aggregate data ---
counts = (
    df.groupby(['country', 'label_name', 'gender'], as_index=False)
    .size()
    .rename(columns={'size': 'n'})
)
counts['total'] = counts.groupby(['country', 'label_name'])['n'].transform('sum')
counts['pct'] = 100 * counts['n'] / counts['total']

# Pivot to Female/Male columns for stacking
pv = (
    counts
    .pivot_table(index=['country', 'label_name'], columns='gender', values='pct', fill_value=0)
    .reindex(columns=genders_order, fill_value=0)
    .reset_index()
)

# Ensure correct order of countries and labels
pv['country'] = pd.Categorical(pv['country'], categories=countries_order, ordered=True)
pv['label_name'] = pd.Categorical(pv['label_name'], categories=labels_order, ordered=True)
pv = pv.sort_values(['country', 'label_name']).reset_index(drop=True)

# --- Plot settings ---
bar_width = 0.18
gap = 0.02
x_groups = np.arange(len(countries_order)) * 0.9
n_labels = len(labels_order)
offsets = (np.arange(n_labels) - (n_labels - 1)/2) * (bar_width + gap)

fig, ax = plt.subplots(figsize=(20, 6))

# Plot stacked bars per cluster-country group
for li, label in enumerate(labels_order):
    rows = pv[pv['label_name'] == label].set_index('country').reindex(countries_order)
    female_h = rows['Female'].to_numpy()
    male_h = rows['Male'].to_numpy()

    x = x_groups + offsets[li]
    ax.bar(x, female_h, width=bar_width, color='#ff7f0e', label='Female' if li == 0 else None)
    ax.bar(x, male_h, width=bar_width, color='#377eb8', bottom=female_h, label='Male' if li == 0 else None)

    # Annotate Female (bottom)
    for xi, val in zip(x, female_h):
        if val > 0:
            ax.text(xi, val/2, f"{val:.0f}%", ha='center', va='center', fontsize=24, color='black')

    # Annotate Male (top)
    for xi, f_val, m_val in zip(x, female_h, male_h):
        if m_val > 0:
            ax.text(xi, f_val + m_val/2, f"{m_val:.0f}%", ha='center', va='center', fontsize=24, color='black')

# --- X axis: cluster labels per country ---
bar_positions = []
bar_ticklabels = []
for g in range(len(countries_order)):
    for li in range(n_labels):
        bar_positions.append(x_groups[g] + offsets[li])
        bar_ticklabels.append(labels_order[li])

ax.set_xticks(bar_positions)
ax.set_xticklabels(bar_ticklabels, fontsize=19, rotation=0, ha='center')

# Country labels below clusters
ax.set_xticks(x_groups, [c.upper() for c in countries_order], minor=True)
ax.tick_params(axis='x', which='minor', length=0, pad=30, labelsize=24)

# Adjust limits
ax.set_xlim(min(bar_positions) - bar_width/2 - 0.05, max(bar_positions) + bar_width/2 + 0.05)
ax.set_ylim(0, 100)
ax.set_ylabel('Percentage', fontsize=20)
ax.tick_params(axis='y', labelsize=24)
ax.grid(axis='y', linestyle='--', alpha=0.5)

# Legend
handles, labels = ax.get_legend_handles_labels()
order = [labels.index('Male'), labels.index('Female')]
ax.legend([handles[i] for i in order], [labels[i] for i in order],
          title='Gender', loc='upper left', fontsize=18, title_fontsize=20)

plt.tight_layout()
plt.show()

# --- Optional: print summary tables ---
if table6:
    gender_dist = df.groupby(['label', 'gender']).size().unstack(fill_value=0)
    gender_dist = gender_dist[['Male', 'Female', 'Uncategorized', 'Non-binary']]
    gender_dist = gender_dist.reindex([0, 1, 2, 3])
    gender_dist.index = gender_dist.index.map(label_names)
    gender_dist['Total'] = gender_dist.sum(axis=1)
    gender_dist.loc['Total'] = gender_dist.sum()
    print(gender_dist)

    print("\nCluster-wise gender percentages:\n")
    gender_dist_counts = df.groupby(['label', 'gender']).size().unstack(fill_value=0)
    gender_dist_counts = gender_dist_counts[['Male', 'Female', 'Uncategorized', 'Non-binary']]
    gender_dist_counts = gender_dist_counts.reindex([0, 1, 2, 3])
    gender_dist_counts.index = gender_dist_counts.index.map(label_names)

    gender_dist_percent = gender_dist_counts.div(gender_dist_counts.sum(axis=1), axis=0) * 100
    gender_dist_percent = gender_dist_percent.round(1)
    total_users = gender_dist_counts.values.sum()
    gender_dist_percent['Total'] = (gender_dist_counts.sum(axis=1) / total_users * 100).round(1)
    total_row = (gender_dist_counts.sum() / total_users * 100).round(1).to_dict()
    total_row['Total'] = 100.0
    gender_dist_percent.loc['Total'] = total_row
    print(gender_dist_percent)

    print("\nCountry-wise gender distribution:\n")
    print(df.groupby('country')['gender'].value_counts().unstack(fill_value=0))