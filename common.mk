# Common Makefile settings for gf180mcu-test project

# Virtual environment settings
ROOT_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
VENV ?= $(ROOT_DIR)/.venv
PYTHON ?= $(VENV)/bin/python
PIP ?= $(VENV)/bin/pip
REQ_STAMP ?= $(VENV)/.requirements.txt.stamp
SHELL := /bin/bash

# Build directories
BUILD_DIR := $(ROOT_DIR)/build
GDS_DIR := $(BUILD_DIR)/gds
DRC_DIR := $(BUILD_DIR)/drc
DIGITAL_DIR := $(BUILD_DIR)/digital

# PDK settings
PDK := gf180mcu
PDK_ROOT ?= /home/tim/.volare
PDK_PATH ?= $(PDK_ROOT)/gf180mcuA
PDK_VARIANTS := 3.3V
STD_CELL_LIBRARY := gf180mcu_fd_sc_mcu7t5v0

# PDK libraries
PDK_LIBRARY ?= $(PDK_PATH)/libs.ref/$(STD_CELL_LIBRARY)/verilog
PDK_CELLS ?= $(PDK_LIBRARY)/primitives.v $(PDK_LIBRARY)/$(STD_CELL_LIBRARY).v

# GF180MCU options
# A: metal_top=30K, mim_option=A, metal_level=3LM
# B: metal_top=11K, mim_option=B, metal_level=4LM
# C: metal_top=9K, mim_option=B, metal_level=5LM
GF180MCU_OPTION ?= C

# Define DRC parameters based on option C by default
DRC_PARAMS := -rd metal_top=9K -rd mim_option=B -rd metal_level=5LM

# Tools
IVERILOG ?= iverilog
VVP ?= vvp
WAVEFORM_VIEWER ?= gtkwave
YOSYS ?= yosys
OPENROAD ?= openroad
OPENLANE ?= $(VENV)/bin/openlane
KLAYOUT ?= klayout

# Verification flags
IVERILOG_FLAGS ?= -DFUNCTIONAL -I$(PDK_LIBRARY)

# Setup the Python virtual environment
$(VENV)/bin/activate:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip

$(REQ_STAMP): $(ROOT_DIR)/requirements.txt | $(VENV)/bin/activate
	$(PIP) install -r $(ROOT_DIR)/requirements.txt
	touch $(REQ_STAMP)

# Directory creation rules
$(BUILD_DIR) $(GDS_DIR) $(DRC_DIR) $(DIGITAL_DIR):
	@mkdir -p $@

# Generic pattern rule for DRC checking of any GDS file
$(DRC_DIR)/%.lyrdb: $(GDS_DIR)/%.gds | $(DRC_DIR)
	@echo "Running DRC check on $<..."
	@mkdir -p $(dir $@)
	$(KLAYOUT) -b -r $(PDK_PATH)/libraries/gf180mcu_fd_pr/latest/rules/klayout/drc/gf180mcu.drc \
		-rd input=$(abspath $<) \
		-rd report=$(abspath $@) \
		$(DRC_PARAMS)
	@echo "DRC report generated: $@"

# Common targets
.PHONY: setup clean shell

setup: $(REQ_STAMP)

clean::
	@echo "Cleaning common build artifacts..."
	@rm -rf $(BUILD_DIR)

shell: setup
	@echo "Starting shell with activated Python virtual environment..."
	@bash --init-file <(echo '. "$(VENV)/bin/activate"')
