#!/usr/bin/env python3
"""
Extract standard cell sizes from PDK and generate a CSV report.

This script traverses PDK standard cell libraries, extracts cell dimensions
from LEF files, and creates a CSV table with cell names and their physical
dimensions in microns.

Usage:
    python extract_stdcell_sizes.py --pdk <pdk_name> [--output <output_file>]

Arguments:
    --pdk       PDK name (default: gf180mcu)
    --output    Output CSV file (default: <pdk>_stdcell_sizes.csv)
"""

import os
import re
import csv
import glob
import argparse
import subprocess
from pathlib import Path
from cell_categorization import categorize_cell

# Regular expression to extract cell size from LEF files
SIZE_PATTERN = re.compile(r'SIZE\s+(\d+\.\d+)\s+BY\s+(\d+\.\d+)\s*;')

def get_pdk_path(pdk_name):
    """Get the PDK path using volare."""
    try:
        # Get volare root path
        volare_root = subprocess.check_output(['volare', 'path'], text=True).strip()

        # Get the specific PDK version path - search for the enabled version
        pdk_versions_path = os.path.join(volare_root, "volare", pdk_name, "versions")

        if not os.path.exists(pdk_versions_path):
            print(f"PDK '{pdk_name}' not found in volare at {pdk_versions_path}")
            return None

        # Try to find enabled version first
        try:
            enabled_version = subprocess.check_output(
                f"find {pdk_versions_path} -name 'enabled' -type l -exec readlink {{}} \\;",
                shell=True, text=True
            ).strip()
            if enabled_version:
                return os.path.join(pdk_versions_path, enabled_version, f"{pdk_name}A")
        except subprocess.CalledProcessError:
            pass

        # Otherwise, use the first version found
        versions = [d for d in os.listdir(pdk_versions_path)
                   if os.path.isdir(os.path.join(pdk_versions_path, d))]
        if versions:
            return os.path.join(pdk_versions_path, versions[0], f"{pdk_name}A")

        return None
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"Error getting PDK path with volare: {e}")
        return None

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

def is_stdcell(s):
    if "fd_sc" in s:
        return True
    if "stdcell" in s:
        return True
    return False


def discover_stdcell_libs(pdk_path):
    """Discover standard cell libraries in the PDK path."""
    if not pdk_path or not os.path.exists(pdk_path):
        print(f"PDK path {pdk_path} does not exist")
        return []

    # Check for libs.ref directory
    libs_ref_path = os.path.join(pdk_path, "libs.ref")
    if not os.path.exists(libs_ref_path):
        print(f"libs.ref directory not found in {pdk_path}")
        return []

    # Find all potential standard cell libraries
    stdcell_libs = []

    for lib_dir in os.listdir(libs_ref_path):
        lib_path = os.path.join(libs_ref_path, lib_dir)

        # Check if this looks like a standard cell library
        # Most PDKs use fd_sc_ prefix for standard cell libraries
        print(lib_path, is_stdcell(lib_path))
        if is_stdcell(lib_dir) and os.path.isdir(lib_path):
            lef_dir = os.path.join(lib_path, "lef")

            if os.path.exists(lef_dir):
                # Check if a matching LEF file exists for this library
                lef_file = os.path.join(lef_dir, f"{lib_dir}.lef")
                if os.path.exists(lef_file):
                    stdcell_libs.append(lib_dir)

    return stdcell_libs


def std_cell_name(cell_name):
    if '__' in cell_name:
        type_part = cell_name.split('__')[1]
        # Remove the drive strength suffix (last part after underscore)
        return '_'.join(type_part.split('_')[:-1]) if '_' in type_part else type_part
    if 'sg13g2' in cell_name:
        return cell_name.replace('sg13g2_', '')


def main():
    parser = argparse.ArgumentParser(description="Extract standard cell sizes from PDK and generate a CSV report.")
    parser.add_argument('--pdk', type=str, default="gf180mcu", help="PDK name (e.g., gf180mcu, sky130)")
    parser.add_argument('--output', type=str, help="Output CSV file (default: <pdk>_stdcell_sizes.csv)")
    args = parser.parse_args()

    pdk_name = args.pdk
    output_file = args.output or f"{pdk_name}_stdcell_sizes.csv"

    # Get PDK path
    pdk_path = get_pdk_path(pdk_name)
    if not pdk_path:
        print(f"Failed to find PDK path for {pdk_name}.")
        return

    # Discover standard cell libraries in the PDK
    stdcell_libs = discover_stdcell_libs(pdk_path)

    if not stdcell_libs:
        print(f"No standard cell libraries found for {pdk_name}.")
        return

    print(f"Found {len(stdcell_libs)} standard cell libraries: {', '.join(stdcell_libs)}")

    # List to store cell data
    cell_data = []

    # Dictionary to track unique cells (to avoid duplicates)
    unique_cells = {}

    print(f"Extracting standard cell sizes from {pdk_name} PDK...")

    # Process each standard cell library
    for lib in stdcell_libs:
        # All libraries are in the same PDK path we discovered earlier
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
            cell_type = std_cell_name(cell_name)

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
    csv_file = output_file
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
