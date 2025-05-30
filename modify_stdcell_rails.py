#!/usr/bin/env python3
"""
modify_stdcell_rails.py

This script modifies GF180MCU standard cell GDS files by:
1. Moving VDD and VSS power rails from Metal 1 to Metal 2
2. Adding small squares of Metal 1 above the contacts for VDD and VSS
3. Adding new vias from Metal 1 to Metal 2 to keep VDD/VSS connected

Usage:
    python modify_stdcell_rails.py <input_gds_path> <output_gds_path>
"""

import sys
import os
from pathlib import Path
import gdsfactory as gf
import numpy as np
import argparse

# Define layer numbers for GF180MCU
# Based on common layer numbering conventions in PDKs
LAYER_M1 = (11, 0)     # Metal 1 layer
LAYER_M2 = (21, 0)     # Metal 2 layer
LAYER_VIA1 = (12, 0)   # Via between Metal 1 and Metal 2
LAYER_CONT = (10, 0)   # Contact layer (guess based on convention)

# Standard cell parameters
STD_CELL_HEIGHT = 5.04  # Standard height for gf180mcu standard cells in µm
                        # (This should be adjusted based on actual cell measurements)

def identify_power_rails(cell, layer=LAYER_M1):
    """
    Identify power rails (VDD/VSS) in the standard cell.
    VDD is typically at the top, VSS at the bottom of the cell.
    
    Args:
        cell: gdsfactory Component containing the standard cell
        layer: Layer to search for power rails
        
    Returns:
        dict: Dictionary with 'vdd' and 'vss' keys containing polygons
    """
    all_m1_polygons = cell.get_polygons(by_spec=layer)
    
    # Calculate cell height
    bbox = cell.bbox
    cell_height = bbox[1][1] - bbox[0][1]
    
    top_rail_polygons = []
    bottom_rail_polygons = []
    
    # Identify horizontal metal lines near top and bottom of cell
    for poly in all_m1_polygons:
        # Check if polygon is a horizontal line (width >> height)
        poly_height = np.max(poly[:, 1]) - np.min(poly[:, 1])
        poly_width = np.max(poly[:, 0]) - np.min(poly[:, 0])
        
        if poly_width > poly_height * 5:  # Horizontal strip
            # Get y-position (average)
            y_avg = np.mean(poly[:, 1])
            
            # Check if near top or bottom
            if y_avg > cell_height * 0.75:  # Near top - VDD
                top_rail_polygons.append(poly)
            elif y_avg < cell_height * 0.25:  # Near bottom - VSS
                bottom_rail_polygons.append(poly)
    
    return {
        'vdd': top_rail_polygons,
        'vss': bottom_rail_polygons
    }

def find_contacts_under_rail(cell, rail_polygons, layer=LAYER_CONT):
    """
    Find contacts under the power rail.
    
    Args:
        cell: gdsfactory Component containing the standard cell
        rail_polygons: List of polygons representing the power rail
        layer: Contact layer to check
        
    Returns:
        list: Positions of contacts (center points)
    """
    contact_positions = []
    all_contacts = cell.get_polygons(by_spec=layer)
    
    # Create bounding boxes for rails to speed up search
    rail_bboxes = []
    for poly in rail_polygons:
        min_x, min_y = np.min(poly, axis=0)
        max_x, max_y = np.max(poly, axis=0)
        rail_bboxes.append(((min_x, min_y), (max_x, max_y)))
    
    # Check which contacts are under rails
    for contact in all_contacts:
        contact_center = np.mean(contact, axis=0)
        
        # Check if contact is under any rail bounding box
        for (min_x, min_y), (max_x, max_y) in rail_bboxes:
            if (min_x <= contact_center[0] <= max_x and 
                min_y <= contact_center[1] <= max_y):
                contact_positions.append(contact_center)
                break
    
    return contact_positions

def create_m1_pad(c, position, size=0.4):
    """
    Create a Metal 1 pad at the given position.
    
    Args:
        c: Component to add the pad to
        position: Center position (x, y) for the pad
        size: Size of the square pad in µm
        
    Returns:
        The created polygon
    """
    # Create a square pad centered at the position
    half_size = size / 2
    x, y = position
    
    pad_poly = [
        (x - half_size, y - half_size),
        (x + half_size, y - half_size),
        (x + half_size, y + half_size),
        (x - half_size, y + half_size)
    ]
    
    return c.add_polygon(pad_poly, layer=LAYER_M1)

def create_via1(c, position, size=0.26):
    """
    Create a Via1 at the given position.
    
    Args:
        c: Component to add the via to
        position: Center position (x, y) for the via
        size: Size of the square via in µm
        
    Returns:
        The created polygon
    """
    # Create a square via centered at the position
    half_size = size / 2
    x, y = position
    
    via_poly = [
        (x - half_size, y - half_size),
        (x + half_size, y - half_size),
        (x + half_size, y + half_size),
        (x - half_size, y + half_size)
    ]
    
    return c.add_polygon(via_poly, layer=LAYER_VIA1)

def modify_stdcell(input_gds, output_gds):
    """
    Modify standard cell GDS by moving power rails from M1 to M2.
    
    Args:
        input_gds: Path to input GDS file
        output_gds: Path to output GDS file
    """
    print(f"Loading GDS file: {input_gds}")
    original_cell = gf.import_gds(input_gds)
    
    if original_cell is None:
        print(f"Failed to load GDS file: {input_gds}")
        return False
    
    # Create a new component with the same name for the modified cell
    modified_cell = gf.Component(name=original_cell.name + "_modified")
    
    # Copy all geometry from original cell to the new one
    # We'll skip Metal 1 power rails later
    for layer, polygons in original_cell.get_polygons(by_layer=True).items():
        for polygon in polygons:
            modified_cell.add_polygon(polygon, layer=layer)
    
    # Identify power rails
    print("Identifying power rails...")
    power_rails = identify_power_rails(original_cell)
    
    # Remove Metal 1 power rails from the modified cell
    print("Removing Metal 1 power rails...")
    all_m1_polygons = modified_cell.get_polygons(by_spec=LAYER_M1)
    
    # Combine all power rail polygons
    all_rail_polygons = power_rails['vdd'] + power_rails['vss']
    
    # Find which Metal 1 polygons to keep (not power rails)
    for poly in all_m1_polygons:
        is_rail = False
        for rail_poly in all_rail_polygons:
            if np.array_equal(poly, rail_poly):
                is_rail = True
                modified_cell.remove_polygon(poly, layer=LAYER_M1)
                break
        
        if not is_rail:
            # Keep all other Metal 1 polygons
            pass
    
    # Create Metal 2 power rails in the same positions
    print("Creating Metal 2 power rails...")
    for rail_type, rail_polygons in power_rails.items():
        for poly in rail_polygons:
            modified_cell.add_polygon(poly, layer=LAYER_M2)
    
    # Find contacts under power rails
    print("Finding contacts under power rails...")
    vdd_contacts = find_contacts_under_rail(original_cell, power_rails['vdd'])
    vss_contacts = find_contacts_under_rail(original_cell, power_rails['vss'])
    
    # Create Metal 1 pads and vias over contacts
    print(f"Creating Metal 1 pads and vias ({len(vdd_contacts) + len(vss_contacts)} total)...")
    
    for position in vdd_contacts:
        # Create Metal 1 pad
        create_m1_pad(modified_cell, position, size=0.4)
        # Create Via1 on top of the pad
        create_via1(modified_cell, position, size=0.26)
    
    for position in vss_contacts:
        # Create Metal 1 pad
        create_m1_pad(modified_cell, position, size=0.4)
        # Create Via1 on top of the pad
        create_via1(modified_cell, position, size=0.26)
    
    # Write modified cell to output GDS
    print(f"Writing modified GDS to: {output_gds}")
    modified_cell.write_gds(output_gds)
    
    return True

def main():
    parser = argparse.ArgumentParser(
        description="Modify GF180MCU standard cell GDS by moving power rails from M1 to M2"
    )
    parser.add_argument(
        "input_gds",
        type=str,
        help="Path to the input GDS file"
    )
    parser.add_argument(
        "output_gds",
        type=str,
        nargs="?",  # Make it optional
        help="Path to the output GDS file (defaults to input_modified.gds)"
    )
    
    args = parser.parse_args()
    
    # Validate input path
    input_path = Path(args.input_gds)
    if not input_path.exists():
        print(f"Error: Input file does not exist: {args.input_gds}")
        return 1
    
    # Generate output path if not provided
    if args.output_gds is None:
        input_stem = input_path.stem
        output_path = input_path.parent / f"{input_stem}_modified.gds"
    else:
        output_path = Path(args.output_gds)
    
    # Make sure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Perform the modification
    success = modify_stdcell(input_path, output_path)
    
    if success:
        print(f"Successfully modified standard cell: {input_path.name}")
        print(f"Output written to: {output_path}")
        return 0
    else:
        print(f"Failed to modify standard cell: {input_path.name}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
