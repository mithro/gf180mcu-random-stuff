#!/usr/bin/env python3
"""
Common utilities for categorizing GF180MCU standard cells.

This module provides functions for categorizing standard cells based on their names,
allowing consistent classification across different scripts.
"""

import re

def categorize_cell(cell_name):
    """Categorize a cell based on its name.
    
    Args:
        cell_name (str): The name of the standard cell
        
    Returns:
        str: The category of the cell (e.g., 'logic_gates', 'flip_flops', etc.)
    """
    # Extract the base name (remove size suffix)
    if not cell_name:
        return "other"

    # For fully qualified names (with double underscores), extract the part after the last '__'
    if "__" in cell_name:
        cell_name = cell_name.split("__")[-1]
    
    # Remove trailing size/strength number if present
    base_name = re.sub(r'_\d+$', '', cell_name)
    
    name_lower = base_name.lower()

    # Define categories with patterns for both GF180MCU and Sky130 cells
    categories = [
        ('clock',       ['clk', 'icgt']),
        ('aoi_oai',     ['aoi', 'oai', 'a21bo', 'a21o', 'a22oi', 'a22o', 'a2bb', 'a31o', 'a32o', 'o2111a', 'o211a', 'o21a', 'o221a']),
        ('arithmetic',  ['add', 'addf', 'addh', 'fa_', 'ha_', 'fa1', 'ha1', 'fa', 'ha']),
        ('buffers',     ['inv', 'buf', 'bufz', 'clkbuf', 'clkinv']),
        ('logic_gates', ['and', 'or', 'nand', 'nor', 'xor', 'xnor', 'maj']),
        ('flip_flops',  ['dff', 'sdff', 'dfxbp', 'dfxtp', 'dfsbp', 'dfstp', 'edfxbp', 'edfxtp', 'sdfrtp', 'sdfxbp', 'sdfxtp', 'sdfrtn']),
        ('latches',     ['lat', 'dlr', 'dlrb', 'dlrbn', 'dlrbp', 'dlrtn', 'dlrtp']),
        ('mux',         ['mux']),
        ('delay',       ['dly']),
        ('special',     ['fill', 'tie', 'endcap', 'antenna', 'hold', 'tap', 'decap', 'lpflow', 'diode']),
    ]

    # Find matching category - exact matches get priority
    for category, patterns in categories:
        # First check for exact matches
        if name_lower in patterns:
            return category
        # Then check for pattern matches
        if any(pattern in name_lower for pattern in patterns):
            return category

    return 'other'