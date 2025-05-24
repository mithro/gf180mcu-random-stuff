# Makefile for lut2 module

# Default target
all: test

# Run tests
test:
	$(MAKE) -C test

clean:
	$(MAKE) -C test clean

#####################################################################
# Digital Implementation Flow for LUTU using OpenROAD
#####################################################################

# Directory for digital implementation files
DIGITAL_DIR := ../../build/digital/lut
SYNTH_DIR := $(DIGITAL_DIR)/synth
PNR_DIR := $(DIGITAL_DIR)/pnr
DIGITAL_GDS_DIR := $(DIGITAL_DIR)/gds

# Path to the GF180MCU PDK from volare
PDK_PATH := /home/tim/.volare/gf180mcuA

# PDK configuration
PDK := gf180mcu
PDK_VARIANTS := 3.3V
STD_CELL_LIBRARY := gf180mcu_fd_sc_mcu7t5v0

# DRC parameters based on option C (metal_top=9K, mim_option=B, metal_level=5LM)
DRC_PARAMS := --variant=C

# Virtual environment variables - passed from parent Makefile
VENV ?= $(realpath ../../.venv)
PYTHON ?= $(VENV)/bin/python

# Tools
YOSYS := yosys
OPENROAD := openroad
OPENLANE := $(VENV)/bin/openlane
DRC_DIR := ../../build/drc

# Source files for lutu
LUTU_VERILOG_SRC := lutu.v ../store/store_2x2.v
LUTU_DESIGN_NAME := lutu

# PDK verilog files
PDK_VERILOG := $(PDK_PATH)/libs.ref/gf180mcu_fd_sc_mcu7t5v0/verilog/gf180mcu_fd_sc_mcu7t5v0.v $(PDK_PATH)/libs.ref/gf180mcu_fd_sc_mcu7t5v0/verilog/primitives.v

# Yosys synthesis configuration for lutu
LUTU_SYNTH_SCRIPT := $(SYNTH_DIR)/lutu_synth.tcl

# OpenLane2 configuration for lutu
LUTU_OPENLANE_CONFIG := $(SYNTH_DIR)/lutu_config.json

# Create digital directories
$(DIGITAL_DIR) $(SYNTH_DIR) $(PNR_DIR) $(DIGITAL_GDS_DIR):
	@mkdir -p $@

# Create Yosys synthesis script for lutu
$(LUTU_SYNTH_SCRIPT): | $(DIGITAL_DIR)
	@mkdir -p $(dir $@)
	@echo "# Synthesis script for $(LUTU_DESIGN_NAME)" > $@
	@echo "read_verilog $(LUTU_VERILOG_SRC)" >> $@
	@echo "read_verilog $(PDK_VERILOG)" >> $@
	@echo "hierarchy -check -top $(LUTU_DESIGN_NAME)" >> $@
	@echo "proc; opt; fsm; opt; memory; opt" >> $@
	@echo "techmap; opt" >> $@
	@echo "dfflibmap -liberty $(PDK_PATH)/libs.ref/$(STD_CELL_LIBRARY)/lib/$(STD_CELL_LIBRARY)__tt_025C_3v30.lib" >> $@
	@echo "abc -liberty $(PDK_PATH)/libs.ref/$(STD_CELL_LIBRARY)/lib/$(STD_CELL_LIBRARY)__tt_025C_3v30.lib" >> $@
	@echo "clean" >> $@
	@echo "write_verilog -noattr $(SYNTH_DIR)/$(LUTU_DESIGN_NAME)_synth.v" >> $@

# Create OpenLane2 configuration file for lutu
$(LUTU_OPENLANE_CONFIG): | $(DIGITAL_DIR)
	@mkdir -p $(dir $@)
	@echo '{' > $@
	@echo '  "DESIGN_NAME": "$(LUTU_DESIGN_NAME)",' >> $@
	@echo '  "VERILOG_FILES": ["$(SYNTH_DIR)/$(LUTU_DESIGN_NAME)_synth.v"],' >> $@
	@echo '  "CLOCK_PORT": "prog_cap[0]",' >> $@
	@echo '  "CLOCK_PERIOD": 10,' >> $@
	@echo '  "PDK": "$(PDK)",' >> $@
	@echo '  "PDK_VARIANT": "$(PDK_VARIANTS)",' >> $@
	@echo '  "CELL_LIBRARY": "$(STD_CELL_LIBRARY)",' >> $@
	@echo '  "PL_TARGET_DENSITY": 0.6,' >> $@
	@echo '  "FP_CORE_UTIL": 50,' >> $@
	@echo '  "SYNTH_ELABORATE_ONLY": false,' >> $@
	@echo '  "SYNTH_NO_FLAT": true,' >> $@
	@echo '  "DESIGN_IS_CORE": false' >> $@
	@echo '}' >> $@

# Synthesis target for lutu
synth-lutu: $(LUTU_VERILOG_SRC) $(LUTU_SYNTH_SCRIPT) | $(SYNTH_DIR)
	@echo "Synthesizing $(LUTU_DESIGN_NAME) using Yosys..."
	$(YOSYS) -c $(LUTU_SYNTH_SCRIPT)
	@echo "Synthesis completed. Output at $(SYNTH_DIR)/$(LUTU_DESIGN_NAME)_synth.v"

# Check for OpenLane installation
check-openlane:
	@. $(VENV)/bin/activate && which openlane > /dev/null 2>&1 || (echo "Error: OpenLane not found. Please run 'make setup-openlane' from the root directory" && exit 1)
	@echo "OpenLane installation found."

# OpenLane2 implementation target for lutu
openlane-lutu: check-openlane synth-lutu $(LUTU_OPENLANE_CONFIG) | $(PNR_DIR) $(DIGITAL_GDS_DIR)
	@echo "Running OpenLane2 flow for $(LUTU_DESIGN_NAME)..."
	@. $(VENV)/bin/activate && $(OPENLANE) --flow=hardening --config=$(LUTU_OPENLANE_CONFIG) --run-dir=$(PNR_DIR)
	@cp $(PNR_DIR)/runs/$(LUTU_DESIGN_NAME)/final/gds/$(LUTU_DESIGN_NAME).gds $(DIGITAL_GDS_DIR)/
	@echo "OpenLane2 flow completed. GDS available at $(DIGITAL_GDS_DIR)/$(LUTU_DESIGN_NAME).gds"

# Check for DRC dependencies
check-drc-deps:
	@$(PYTHON) -c "import docopt" > /dev/null 2>&1 || (echo "Error: Python package 'docopt' not found. Please run 'make setup' from the root directory" && exit 1)
	@echo "DRC dependencies found."

# DRC check for the generated GDS of lutu
drc-lutu: openlane-lutu check-drc-deps | $(DRC_DIR)
	@mkdir -p $(DRC_DIR)/digital/lut
	@echo "Running DRC check on $(LUTU_DESIGN_NAME).gds..."
	$(PYTHON) $(PDK_PATH)/libs.tech/klayout/drc/run_drc.py \
		--path=$(realpath $(DIGITAL_GDS_DIR))/$(LUTU_DESIGN_NAME).gds \
		--run_dir=$(realpath $(DRC_DIR))/digital/lut/ \
		$(DRC_PARAMS)
	@echo "DRC report generated: $(DRC_DIR)/digital/lut/$(LUTU_DESIGN_NAME)_drc.lyrdb"

# View GDS in KLayout for lutu
view-lutu-gds: openlane-lutu
	@. $(VENV)/bin/activate && klayout $(DIGITAL_GDS_DIR)/$(LUTU_DESIGN_NAME).gds &

# Full digital flow target for lutu
lutu-flow: synth-lutu openlane-lutu drc-lutu
	@echo "Complete digital flow for $(LUTU_DESIGN_NAME) finished successfully."

.PHONY: all test clean synth-lutu openlane-lutu drc-lutu view-lutu-gds lutu-flow check-openlane check-drc-deps
