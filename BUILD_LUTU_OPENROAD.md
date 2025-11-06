# Building LUTU with OpenROAD

This document describes the process and requirements for building the LUTU (Universal Look-Up Table) example with OpenROAD.

## Overview

The LUTU module is a universal LUT structure with:
- 4-bit input (in[3:0])
- 3-bit output (out[2:0])
- Programmable configuration using GF180MCU standard cells
- Can implement 4096 different logic functions

## Build Requirements

### Required Tools

1. **Yosys** - For Verilog synthesis
   - Used to prepare the design and preserve standard cell instantiations
   - Not currently installed in this environment

2. **OpenROAD** - For place and route
   - Required for the full digital implementation flow
   - Not currently installed in this environment

3. **GF180MCU PDK** - Process Design Kit
   - Can be installed using `volare` (already installed in virtual environment)
   - PDK path expected at: `./gf180mcu-pdk` or `/home/tim/.volare/gf180mcuA`

### Python Dependencies

Already installed via `make setup`:
- gdsfactory >= 7.11.2
- volare >= 0.12.0
- klayout (for DRC)
- openlane (optional, can be installed via `make setup-openlane`)

## Build Process

### 1. Setup Python Environment

```bash
make setup
```

This creates a Python virtual environment and installs required dependencies.

### 2. Install OpenLane (Optional)

```bash
make setup-openlane
```

This installs OpenLane in the virtual environment, but note that Yosys and OpenROAD
are still required as separate system installations.

### 3. Install PDK

Using volare:

```bash
source .venv/bin/activate
volare enable --pdk gf180mcu <version-hash>
```

Or download the PDK and place it at `./gf180mcu-pdk/`

### 4. Install Yosys and OpenROAD

These tools need to be installed system-wide or added to PATH:

**Option A: Using package manager (Ubuntu/Debian)**
```bash
# Installation methods vary by system
# Check OSS CAD Suite or build from source
```

**Option B: Using OSS CAD Suite**
```bash
# Download from https://github.com/YosysHQ/oss-cad-suite-build/releases
# Extract and add to PATH
```

### 5. Build LUTU

Once all requirements are met:

```bash
# Synthesis only
make -C modules/lut synth-lutu

# Full OpenLane flow (place and route)
make -C modules/lut openlane-lutu

# Complete flow including DRC
make -C modules/lut lutu-flow
```

Or from the root directory:

```bash
make lutu-pr
```

## Build Targets

### synth-lutu
- Runs Yosys synthesis with minimal flow
- Preserves direct standard cell instantiations
- Generates: `build/digital/lut/synth/lutu_synth.v`

### openlane-lutu
- Runs complete OpenLane2 place and route flow
- Generates GDS layout
- Output: `build/digital/lut/gds/lutu.gds`

### drc-lutu
- Runs Design Rule Check on generated GDS
- Report: `build/drc/digital/lut/lutu_drc.lyrdb`

### lutu-flow
- Runs complete flow: synthesis → P&R → DRC

## Current Status

### Completed
✓ Python environment setup
✓ Dependencies installed (gdsfactory, volare, etc.)
✓ Fixed module-common.mk path issue for proper Makefile inclusion
✓ Verified build system structure

### Missing
✗ Yosys installation - required for synthesis
✗ OpenROAD installation - required for place and route
✗ GF180MCU PDK installation - can be installed with volare

## Files Involved

### Source Files
- `modules/lut/lutu.v` - Main LUTU module
- `modules/store/store_2x2.v` - 2x2 storage element (4 latches)

### Generated Files
- `build/digital/lut/synth/lutu_synth.tcl` - Yosys synthesis script (auto-generated)
- `build/digital/lut/synth/lutu_synth.v` - Synthesized netlist
- `build/digital/lut/synth/lutu_config.json` - OpenLane configuration (auto-generated)
- `build/digital/lut/gds/lutu.gds` - Final layout (after P&R)

## Design Details

The LUTU design instantiates:
- 3x `store_2x2` modules (each containing 4 latches)
- 3x `gf180mcu_fd_sc_mcu7t5v0__mux4_1` (4-to-1 multiplexers)
- Uses GF180MCU 7T 5V standard cell library

## Next Steps

To complete the build:

1. Install Yosys (version 0.9+ recommended)
2. Install OpenROAD (latest stable version)
3. Install GF180MCU PDK via volare
4. Run the build targets as described above

## References

- [OpenROAD Project](https://github.com/The-OpenROAD-Project/OpenROAD)
- [Yosys](https://github.com/YosysHQ/yosys)
- [GF180MCU PDK](https://github.com/google/gf180mcu-pdk)
- [Volare PDK Manager](https://github.com/efabless/volare)
- [OpenLane](https://github.com/The-OpenROAD-Project/OpenLane)
