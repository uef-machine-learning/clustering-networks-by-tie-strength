# -*- coding: utf-8 -*-
"""
Plot distributions of pre-processed Twitter interaction measures.

This script demonstrates preprocessing steps such as cleaning and filtering 
(outlier removal), and visualizes the distributions of selected interaction 
measures across different countries. 

It uses KDE plots (density plots) to compare distributions before and after 
cleaning/filtering.

Requires:
- util.py functions: min_max_normalize, filtering_std, filtering_iqr, filtering_mad
- pandas, numpy, seaborn, matplotlib

Input:
- CSV file located at: data/df.csv
  Must contain: interactions, interactions_p, social_similarities, outliers, country

Usage:
    python 3_plot_preprocessing.py
"""

import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

from util import min_max_normalize, filtering_std, filtering_iqr, filtering_mad

np.random.seed(42)

# --- Visualization settings ---
colors = {'au': '#6A0DAD', 'nordic': '#1b9e77', 'uk': '#e74c3c', 'us': '#3498db', 'rand': '#A0522D'}
labels = {'au': 'AU', 'nordic': 'Nordic', 'uk': 'UK', 'us': 'US', 'rand': 'Random'}
measures = {'interactions': 'IS', 'interactions_p': 'RIS',
            'social_similarities': 'SS', 'outliers': 'OUT'}
locs = ['uk', 'au', 'us', 'nordic']

# Choose which measure to visualize
selected_measure = 'interactions'

# --- Load dataset (fixed path) ---
df = pd.read_csv('data/df.csv')

# Select relevant columns
columns = ['interactions', 'interactions_p', 'social_similarities', 'outliers']
df = df[columns + ['country']]

# --- Cleaning step ---
df_cleaned = df[
    (df['outliers'] != 100) &
    (df['interactions'] != 0) &
    (df['interactions_p'] != 0) &
    (df['social_similarities'] != 0)
].reset_index(drop=True)

# --- Filtering step (Median Absolute Deviation method) ---
df_filtered = filtering_mad(df, columns, 2).reset_index(drop=True)

# --- Combined cleaning + filtering ---
df_clean_filter = filtering_mad(df_cleaned, columns, 2).reset_index(drop=True)

# Choose which datasets to compare in the plots
data_mode = {
    'Raw data': df,
    'Cleaned + Filtered': df_clean_filter
}

# --- Plotting ---
font_size = 24
plt.rcParams.update({'font.size': font_size})
fig, axes = plt.subplots(len(data_mode), len(locs), figsize=(18, 8))

for idx_mode, (mode_name, dataset) in enumerate(data_mode.items()):
    for idx_loc, loc in enumerate(locs):
        # Extract values for one region and normalize them
        x = dataset[dataset['country'] == loc][selected_measure].tolist()
        x = min_max_normalize(x)
        x = [round(item, 2) for item in x]

        # Plot KDE density
        sns.kdeplot(x=x, ax=axes[idx_mode][idx_loc], fill=True,
                    color=colors[loc], label=labels[loc], alpha=1)

        # Add annotation with mean and std
        mean = round(np.mean(x), 2)
        std = round(np.std(x), 2)
        axes[idx_mode][idx_loc].text(0.7, 0.65, f'μ={mean}\nσ={std}',
                                     transform=axes[idx_mode][idx_loc].transAxes,
                                     ha='center', fontsize=font_size)

        # Simplify y-axis
        axes[idx_mode][idx_loc].set_yticks([])
        if idx_loc == 0:
            axes[idx_mode][idx_loc].set_ylabel('Density', fontsize=font_size)

        # Add mode label at row edge
        axes[idx_mode][-1].text(1.05, 0.5, mode_name,
                                transform=axes[idx_mode][-1].transAxes,
                                ha='left', va='center',
                                fontsize=font_size, rotation=90)

        # Keep consistent limits
        axes[idx_mode][idx_loc].set_xlim((-0.25, 1.25))
        axes[idx_mode][idx_loc].grid(linestyle='--', axis='x', color='gray')

        # Add country titles on first row only
        if idx_mode == 0:
            axes[idx_mode][idx_loc].set_title(labels[loc], fontsize=font_size)

        # Set x-ticks
        x_ticks = ['0', '', '0.5', '', '1']
        if idx_mode == len(data_mode) - 1:
            axes[idx_mode][idx_loc].set_xticks(np.arange(0, 1.25, 0.25), x_ticks)
            axes[idx_mode][idx_loc].set_xlabel(measures[selected_measure], fontsize=font_size)
        else:
            axes[idx_mode][idx_loc].set_xticks(np.arange(0, 1.25, 0.25), [])

plt.tight_layout()
plt.subplots_adjust(hspace=0.1)
plt.show()
