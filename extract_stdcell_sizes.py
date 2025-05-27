#!/usr/bin/env python3
"""
Extract standard cell sizes from GF180MCU PDK and generate a CSV report.

This script traverses the GF180MCU PDK standard cell libraries, extracts
cell dimensions from LEF files, and creates a CSV table with cell names
and their physical dimensions in microns.
"""

import os
import re
import csv
import glob
import subprocess
from pathlib import Path
from cell_categorization import categorize_cell

# PDK path - use volare to get PDK location
try:
    PDK_ROOT = subprocess.check_output(['volare', 'path'], text=True).strip()
except (subprocess.CalledProcessError, FileNotFoundError):
    # Fallback to local directory if volare is not available
    PDK_ROOT = os.getcwd()

# Update PDK paths to handle both GF180MCU and Sky130
PDK_PATHS = {
    "gf180mcu": os.path.join(PDK_ROOT, "gf180mcuA"),
    "sky130": os.path.join(PDK_ROOT, "sky130A")
}

# Standard cell libraries to process
STDCELL_LIBS = [
    "gf180mcu_fd_sc_mcu7t5v0",  # 7 track
    "gf180mcu_fd_sc_mcu9t5v0",  # 9 track
]

# Add support for Sky130 PDK
SKY130_LIBS = [
    "sky130_fd_sc_hd",  # High density
    "sky130_fd_sc_hs",  # High speed
    "sky130_fd_sc_ms",  # Medium speed
    "sky130_fd_sc_ls",  # Low speed
    "sky130_fd_sc_hdll" # High density, low leakage
]

# Extend the list of standard cell libraries to include Sky130
STDCELL_LIBS.extend(SKY130_LIBS)

# Regular expression to extract cell size from LEF files
SIZE_PATTERN = re.compile(r'SIZE\s+(\d+\.\d+)\s+BY\s+(\d+\.\d+)\s*;')

def extract_cell_size(lef_file):
    """Extract cell width and height from a LEF file."""
    try:
        with open(lef_file, 'r') as file:
            content = file.read()
            match = SIZE_PATTERN.search(content)
            if match:
                width = float(match.group(1))
                height = float(match.group(2))
                return width, height
            else:
                print(f"Warning: Could not find size in {lef_file}")
                return None, None
    except Exception as e:
        print(f"Error reading {lef_file}: {e}")
        return None, None

def extract_cell_name_from_path(path):
    """Extract the cell name from the file path."""
    # Extract the basename without extension
    basename = os.path.basename(path)
    return basename.split('.')[0]

def extract_cells_from_consolidated_lef(lef_file):
    """Extract all cell sizes from a consolidated LEF file."""
    cell_data = []

    try:
        with open(lef_file, 'r') as file:
            content = file.read()

            # Find all MACRO definitions
            macro_pattern = re.compile(r'MACRO\s+(\S+).*?SIZE\s+(\d+\.\d+)\s+BY\s+(\d+\.\d+)\s*;.*?END\s+\1', re.DOTALL)
            matches = macro_pattern.findall(content)

            for match in matches:
                cell_name = match[0]
                width = float(match[1])
                height = float(match[2])
                cell_data.append((cell_name, width, height))

    except Exception as e:
        print(f"Error reading consolidated LEF file {lef_file}: {e}")

    return cell_data

def main():
    # List to store cell data
    cell_data = []

    # Dictionary to track unique cells (to avoid duplicates)
    unique_cells = {}

    print("Extracting standard cell sizes from GF180MCU PDK...")

    # Process each standard cell library
    for lib in STDCELL_LIBS:
        # Determine the PDK path based on the library name
        if lib.startswith("gf180mcu"):
            pdk_path = PDK_PATHS["gf180mcu"]
        elif lib.startswith("sky130"):
            pdk_path = PDK_PATHS["sky130"]
        else:
            print(f"Unknown library prefix for {lib}")
            continue

        lef_file = os.path.join(pdk_path, "libs.ref", lib, "lef", f"{lib}.lef")

        # Skip if library doesn't exist
        if not os.path.exists(lef_file):
            print(f"LEF file not found: {lef_file}")
            continue

        print(f"Processing library: {lib}")

        # Extract all cells from the consolidated LEF file
        cells_in_lef = extract_cells_from_consolidated_lef(lef_file)

        for cell_name, width, height in cells_in_lef:
            # Skip if we've already processed this cell
            if cell_name in unique_cells:
                continue

            # Calculate cell area
            area = width * height

            # Get cell category/group
            group = categorize_cell(cell_name)

            # Extract cell type from cell name (part after __ and before the last _)
            # e.g., gf180mcu_fd_sc_mcu7t5v0__addf_1 -> addf
            if '__' in cell_name:
                type_part = cell_name.split('__')[1]
                # Remove the drive strength suffix (last part after underscore)
                cell_type = '_'.join(type_part.split('_')[:-1]) if '_' in type_part else type_part
            else:
                cell_type = 'standard_cell'

            # Store cell data
            cell_info = {
                'library': lib,
                'type': cell_type,
                'name': cell_name,
                'width_um': width,
                'height_um': height,
                'area_um2': area,
                'group': group
            }

            cell_data.append(cell_info)
            unique_cells[cell_name] = True

    # Sort data by library and cell name
    cell_data.sort(key=lambda x: (x['library'], x['name']))

    # Write CSV file
    csv_file = "gf180mcu_stdcell_sizes.csv"
    with open(csv_file, 'w', newline='') as file:
        fieldnames = ['library', 'type', 'name', 'width_um', 'height_um', 'area_um2', 'group']
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        for cell in cell_data:
            writer.writerow(cell)

    # Print group statistics
    print("\nCell categorization summary:")
    group_stats = {}
    for cell in cell_data:
        group = cell['group']
        if group not in group_stats:
            group_stats[group] = 0
        group_stats[group] += 1

    for group, count in sorted(group_stats.items(), key=lambda x: x[1], reverse=True):
        print(f"  {group}: {count} cells")

    print(f"\nSuccessfully extracted {len(cell_data)} cell sizes.")
    print(f"CSV report written to: {csv_file}")

if __name__ == "__main__":
    main()