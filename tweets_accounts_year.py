# -*- coding: utf-8 -*-
"""
Plot yearly trends of Twitter accounts and tweets across regions.

This script reads pre-aggregated yearly user and tweet frequency data 
from JSON files (generated separately) and visualizes them as bar charts. 
Regions included: Nordic countries, UK, US, and Australia.

Requires:
- util.read_json(): helper function to load JSON data into Python dicts
- JSON input files located in the "json/" directory
- matplotlib, numpy, collections

Usage:
    Toggle `users` and `tweets` flags below to control whether account 
    or tweet statistics are plotted.
"""

import matplotlib.pyplot as plt
import util
from collections import Counter
import numpy as np

# Flags to control what to plot
users = False   # set True to plot user account frequencies
tweets = True   # set True to plot tweet frequencies

if users:
    # === Collecting account frequencies ===
    fi = {int(key): sum(value.values()) for key, value in util.read_json("json/user_year_month_freq_FI.json").items()}
    se = {int(key): sum(value.values()) for key, value in util.read_json("json/user_year_month_freq_SE.json").items()}
    no = {int(key): sum(value.values()) for key, value in util.read_json("json/user_year_month_freq_NO.json").items()}
    dk = {int(key): sum(value.values()) for key, value in util.read_json("json/user_year_month_freq_Dk.json").items()}
    ic = {int(key): sum(value.values()) for key, value in util.read_json("json/user_year_month_freq_IS.json").items()}

    # Aggregate Nordic countries
    nordic = dict(Counter(fi) + Counter(se) + Counter(no) + Counter(dk) + Counter(ic))
    nordic = dict(sorted(nordic.items()))
    del fi, se, no, dk, ic

    # Other regions
    uk = {int(key): sum(value.values()) for key, value in util.read_json("json/user_year_month_freq_uk.json").items()}
    us = {int(key): sum(value.values()) for key, value in util.read_json("json/user_year_month_freq_us.json").items()}
    au = {int(key): sum(value.values()) for key, value in util.read_json("json/user_year_month_freq_au.json").items()}

    # Sort and clean edge cases
    uk = dict(sorted(uk.items()))
    us = dict(sorted(us.items()))
    au = dict(sorted(au.items()))

    # === Plotting ===
    colors = {'au': '#6A0DAD', 'nordic': '#1b9e77', 'uk': '#e74c3c', 'us': '#3498db'}
    data = {'uk': uk, 'au': au, 'us': us, 'nordic': nordic}
    locs = ['uk', 'au', 'us', 'nordic']
    labels = {'au': 'AU', 'nordic': 'Nordic', 'uk': 'UK', 'us': 'US'}

    font_size = 20
    plt.rcParams.update({'font.size': font_size})
    fig, axes = plt.subplots(1, 4, figsize=(20, 5))

    for i, loc in enumerate(locs):
        x_values = list(map(str, data[loc].keys()))
        y_values = list(data[loc].values())

        axes[i].bar(x_values, y_values, color=colors[loc])

        # Set region-specific y-axis scales
        if loc in ['us', 'au']:
            axes[i].set_yticks(np.linspace(5000, 20000, 4))
            axes[i].set_yticklabels(['5k', '10k', '15k', '20k'])
            axes[i].set_ylim(0, 21000)
        elif loc == 'uk':
            axes[i].set_yticks(np.linspace(2000, 8000, 4))
            axes[i].set_yticklabels(['2k', '4k', '6k', '8k'])
            axes[i].set_ylim(0, 8000)
        else:  # nordic
            axes[i].set_yticks(np.linspace(15000, 60000, 4))
            axes[i].set_yticklabels(['15k', '30k', '45k', '60k'])

        # Reduce x-axis ticks to avoid clutter
        selected_xticks = np.linspace(0, len(x_values) - 1, 3, dtype=int)
        axes[i].set_xticks(selected_xticks)
        axes[i].set_xticklabels([x_values[j] for j in selected_xticks])

        # Add region label
        axes[i].text(
            0.6, 0.9,
            labels[loc],
            transform=axes[i].transAxes,
            fontsize=24,
            ha='center',
            fontweight='bold'
        )

        # Label only first subplot’s y-axis
        if i == 0:
            axes[i].set_ylabel("Accounts")

        axes[i].grid(axis='y', linestyle='--', alpha=0.7)

    plt.tight_layout()
    plt.show()


if tweets:
    # === Collecting tweet frequencies ===
    fi = {int(key): sum(value.values()) for key, value in util.read_json("json/tweets_year_month_freq_FI.json").items()}
    se = {int(key): sum(value.values()) for key, value in util.read_json("json/tweets_year_month_freq_SE.json").items()}
    no = {int(key): sum(value.values()) for key, value in util.read_json("json/tweets_year_month_freq_NO.json").items()}
    dk = {int(key): sum(value.values()) for key, value in util.read_json("json/tweets_year_month_freq_Dk.json").items()}
    ic = {int(key): sum(value.values()) for key, value in util.read_json("json/tweets_year_month_freq_IS.json").items()}

    nordic = dict(Counter(fi) + Counter(se) + Counter(no) + Counter(dk) + Counter(ic))
    nordic = dict(sorted(nordic.items()))
    del fi, se, no, dk, ic

    uk = {int(key): sum(value.values()) for key, value in util.read_json("json/tweets_year_month_freq_uk.json").items()}
    us = {int(key): sum(value.values()) for key, value in util.read_json("json/tweets_year_month_freq_us.json").items()}
    au = {int(key): sum(value.values()) for key, value in util.read_json("json/tweets_year_month_freq_au.json").items()}

    uk = dict(sorted(uk.items()))
    us = dict(sorted(us.items()))
    au = dict(sorted(au.items()))
    del au[2023]; del nordic[2023]

    # === Plotting ===
    colors = {'au': '#6A0DAD', 'nordic': '#1b9e77', 'uk': '#e74c3c', 'us': '#3498db'}
    data = {'uk': uk, 'au': au, 'us': us, 'nordic': nordic}
    locs = ['uk', 'au', 'us', 'nordic']
    labels = {'au': 'AU', 'nordic': 'Nordic', 'uk': 'UK', 'us': 'US'}

    font_size = 20
    plt.rcParams.update({'font.size': font_size})
    fig, axes = plt.subplots(1, 4, figsize=(20, 5))

    for i, loc in enumerate(locs):
        x_values = list(map(str, data[loc].keys()))
        y_values = list(data[loc].values())

        axes[i].bar(x_values, y_values, color=colors[loc])

        # Set y-axis scales
        if loc in ['uk', 'nordic', 'au']:
            axes[i].set_yticks(np.linspace(5000000, 35000000, 4))
            axes[i].set_yticklabels(['5M', '15M', '25M', '35M'])
            axes[i].set_ylim(0, 35000000)
        else:  # US
            axes[i].set_yticks(np.linspace(15000000, 75000000, 5))
            axes[i].set_yticklabels(['15M', '30M', '45M', '60M', '75M'])

        # Reduce x-axis ticks
        selected_xticks = np.linspace(0, len(x_values) - 1, 3, dtype=int)
        axes[i].set_xticks(selected_xticks)
        axes[i].set_xticklabels([x_values[j] for j in selected_xticks])

        # Add region label
        axes[i].text(
            0.6, 0.9,
            labels[loc],
            transform=axes[i].transAxes,
            fontsize=24,
            ha='center',
            fontweight='bold'
        )

        axes[i].set_xlabel("Year")
        if i == 0:
            axes[i].set_ylabel("Tweets")

        axes[i].grid(axis='y', linestyle='--', alpha=0.7)

    plt.tight_layout()
    plt.show()
