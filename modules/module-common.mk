# Common Makefile settings for module directories

# Include the project-wide common settings
# Get the directory where this makefile is located
MODULE_COMMON_DIR := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
include $(MODULE_COMMON_DIR)../common.mk

# Module-specific settings
SYNTH_DIR ?= $(DIGITAL_DIR)/$(MODULE_NAME)/synth
PNR_DIR ?= $(DIGITAL_DIR)/$(MODULE_NAME)/pnr
MODULE_GDS_DIR ?= $(DIGITAL_DIR)/$(MODULE_NAME)/gds

# Create module-specific directories
$(SYNTH_DIR) $(PNR_DIR) $(MODULE_GDS_DIR):
	@mkdir -p $@

# Standard target for running tests in the test directory
test:
	$(MAKE) -C test

# Generic clean rule
clean:: clean-module

clean-module::
	@echo "Cleaning $(MODULE_NAME) module artifacts..."
	@rm -rf $(SYNTH_DIR) $(PNR_DIR) $(MODULE_GDS_DIR)
	@if [ -d test ]; then $(MAKE) -C test clean; fi
