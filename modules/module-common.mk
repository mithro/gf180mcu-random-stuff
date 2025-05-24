# Common Makefile settings for module directories

# Include the project-wide common settings
include $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../..)/common.mk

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
clean-module:
	@echo "Cleaning $(MODULE_NAME) module artifacts..."
	@rm -rf $(SYNTH_DIR) $(PNR_DIR) $(MODULE_GDS_DIR)
	$(MAKE) -C test clean
