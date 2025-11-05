# GF180MCU Random Stuff

A collection of tools and utilities for working with the GF180MCU Process Design Kit (PDK) and other open-source PDKs. This repository provides Python scripts for analyzing standard cells, generating GDSII layouts, and performing various IC design tasks.

## Overview

This toolkit provides utilities for:

- **Standard Cell Analysis**: Extract and analyze standard cell dimensions and characteristics from multiple PDKs
- **Layout Generation**: Create metal grids, via arrays, and custom structures using gdsfactory
- **Cell Modification**: Modify standard cell layouts programmatically
- **Digital Flows**: Build digital modules with place-and-route capabilities
- **DRC Verification**: Run Design Rule Checks on generated layouts

## Supported PDKs

- **GF180MCU** (GlobalFoundries 180nm MCU)
- **Sky130** (SkyWater 130nm)
- **IHP-SG13G2** (IHP 130nm SiGe BiCMOS)

## Features

### Standard Cell Utilities

- **extract_stdcell_sizes.py**: Extracts standard cell dimensions from PDK LEF files and generates CSV reports with cell metadata including width, height, area, and functional category
- **cell_categorization.py**: Categorizes standard cells by function (logic gates, flip-flops, latches, buffers, etc.)
- **stdcell_grid.py**: Creates visual grids of standard cells organized by type and size

### Layout Generators

- **metal_grid_with_vias.py**: Generates metal grids with vias at intersection points
  - Configurable grid size, line count, and metal widths
  - Uses Metal 5 (horizontal) and Metal 6/Top Metal (vertical)
  - Automatic via placement at crossings

- **dense_via_array.py**: Creates the densest possible via arrays while respecting design rules
  - Optimized via spacing and arrangement
  - Multiple pattern options (simple, stripes, optimized)
  - Design-rule compliant layouts

- **modify_stdcell_rails.py**: Modifies standard cell power rails
  - Moves VDD/VSS rails from Metal 1 to Metal 2
  - Adds Metal 1 squares above contacts
  - Inserts vias to maintain connectivity

### Digital Modules

The `modules/` directory contains digital design implementations:
- **lut**: Look-Up Table implementations
- **pbuf**: Pipeline buffers
- **store**: Storage elements
- **store4**: 4-bit storage

## Installation

### Prerequisites

- Python 3.8 or higher
- Make

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd gf180mcu-random-stuff
```

2. Set up the virtual environment and install dependencies:
```bash
make setup
```

3. (Optional) Install OpenLane for place-and-route:
```bash
make setup-openlane
```

4. (Optional) Install complete P&R toolchain:
```bash
make setup-pnr
```

## Usage

### Quick Start

Generate all outputs:
```bash
make all
```

### Standard Cell Analysis

Extract standard cell sizes from a PDK:
```bash
# For GF180MCU (default)
./extract_stdcell_sizes.py --pdk gf180mcu

# For Sky130
./extract_stdcell_sizes.py --pdk sky130 --output sky130_stdcell_sizes.csv

# For IHP-SG13G2
./extract_stdcell_sizes.py --pdk ihp-sg13g2
```

Output CSV files contain:
- Library name
- Cell type
- Full cell name
- Width (μm)
- Height (μm)
- Area (μm²)
- Functional group category

### Layout Generation

Generate metal grids:
```bash
make metal-grid
```

Generate dense via arrays:
```bash
make dense-via-array
```

Run standard cell grid generation:
```bash
make run
```

### Design Rule Checking

Run DRC on all generated layouts:
```bash
make drc
```

Run DRC on specific layout types:
```bash
make drc-metal-grid      # Check metal grid layouts
make drc-dense-via-array # Check via array layouts
```

Run DRC on a specific file:
```bash
make drc-file FILE=path/to/design.gds
```

DRC reports are generated in `build/drc/` with `.lyrdb` format (KLayout database).

### Building Digital Modules

Build all digital modules:
```bash
make modules
```

Run place-and-route for specific module:
```bash
make lutu-pr  # Place and route for LUT module
```

## Project Structure

```
.
├── Makefile                      # Main build system
├── common.mk                     # Common Makefile settings
├── requirements.txt              # Python dependencies
├── LICENSE                       # Apache 2.0 License
│
├── extract_stdcell_sizes.py      # Cell dimension extraction
├── cell_categorization.py        # Cell categorization utilities
├── stdcell_grid.py               # Cell grid generator
├── metal_grid_with_vias.py       # Metal grid generator
├── dense_via_array.py            # Via array generator
├── modify_stdcell_rails.py       # Cell rail modification
├── generate_store.py             # Store generation utility
│
├── *_stdcell_sizes.csv           # Generated cell data
│
├── modules/                      # Digital design modules
│   ├── Makefile                  # Module build system
│   ├── lut/                      # Look-up tables
│   ├── pbuf/                     # Pipeline buffers
│   ├── store/                    # Storage elements
│   └── store4/                   # 4-bit storage
│
└── scripts/                      # Helper scripts
```

## Output Directories

Generated files are organized in `build/`:
- `build/gds/`: Generated GDSII layout files
- `build/drc/`: DRC reports and results

## Requirements

Core dependencies:
- gdsfactory >= 7.11.2
- docopt
- requests >= 2.31.0
- numpy >= 1.24.0
- gf180mcu

Place and Route:
- volare >= 0.12.0
- openlane (optional)
- klayout (for DRC)

## Cell Categories

The cell categorization system groups cells into:

- **logic_gates**: AND, OR, NAND, NOR, XOR, XNOR, MAJ
- **buffers**: Inverters, buffers, tri-state buffers
- **flip_flops**: D flip-flops, scan flip-flops
- **latches**: Latches and level-sensitive storage
- **mux**: Multiplexers
- **aoi_oai**: AND-OR-Invert and OR-AND-Invert gates
- **arithmetic**: Adders, half adders, full adders
- **clock**: Clock buffers, gates, and management
- **delay**: Delay cells
- **special**: Fill, tie, decap, antenna, hold cells
- **other**: Uncategorized cells

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is licensed under the Apache License 2.0. See the [LICENSE](LICENSE) file for details.

## References

- [GF180MCU PDK](https://github.com/google/gf180mcu-pdk)
- [SkyWater SKY130 PDK](https://github.com/google/skywater-pdk)
- [gdsfactory](https://github.com/gdsfactory/gdsfactory)
- [OpenLane](https://github.com/The-OpenROAD-Project/OpenLane)

## Acknowledgments

This project uses open-source PDKs and tools provided by the open-source silicon community.
