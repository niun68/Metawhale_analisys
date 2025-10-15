#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Plot helpers to keep styling consistent.
"""
import matplotlib.pyplot as plt

def save_barh(labels, values, out_path, xlabel="", title=""):
    plt.figure(figsize=(10, max(4, 0.35*len(labels))))
    y = list(range(len(labels)))
    plt.barh(y, values)
    plt.yticks(y, labels)
    plt.xlabel(xlabel)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()

def save_line(dates, counts, out_path, ylabel="count", title=""):
    plt.figure(figsize=(10,4))
    plt.plot(dates, counts)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
