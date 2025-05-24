# Makefile for pbuf module tests

# Include common test settings
include $(abspath $(dir $(lastword $(MAKEFILE_LIST))))/../../test-common.mk

# Define module-specific variables
SRC = ../pbuf.v ../../store/store_3x2.v
TEST_SRC = pbuf_test.v
OUTPUT = pbuf_test
VCD = pbuf_test.vcd
TEST_DEPS = $(TEST_SRC) $(SRC)

# Default target
all: test

# Compile the test
$(OUTPUT): $(SRC) $(TEST_SRC) $(PDK_CELLS)
	$(IVERILOG) $(IVERILOG_FLAGS) -o $(OUTPUT) $(TEST_SRC) $(SRC) $(PDK_CELLS)

# Run the test
test: $(OUTPUT)
	$(VVP) $(OUTPUT)

# View waveform
wave: $(VCD)
	$(WAVEFORM_VIEWER) $(VCD) &

# Override the clean target from test-common.mk
clean::
	rm -f $(OUTPUT) $(VCD)

.PHONY: all test wave