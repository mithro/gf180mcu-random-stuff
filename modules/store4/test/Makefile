# Makefile for store4 module tests

# Include common test settings
include $(abspath $(dir $(lastword $(MAKEFILE_LIST))))/../../test-common.mk

# Define module-specific variables
SRC = ../store4.v
TEST_SRC = store4_test.v
OUTPUT = store4_test
VCD = store4_test.vcd
TEST_DEPS = $(TEST_SRC) $(SRC)

# Default target
all: test

# Compile the test
$(OUTPUT): $(SRC) $(TEST_SRC) $(PDK_CELLS)
	$(IVERILOG) $(IVERILOG_FLAGS) -o $(OUTPUT) $(TEST_SRC) $(SRC) $(PDK_CELLS)

# Run the test
test: $(OUTPUT)
	@echo "Running store4 tests..."
	@$(VVP) $(OUTPUT) || (echo "ERROR: store4 tests failed!" && exit 1)
	@echo "store4 tests passed successfully!"
	
# View waveform
view: test
	$(WAVEFORM_VIEWER) $(VCD) &

# Clean up generated files
clean:
	rm -f $(OUTPUT) $(VCD)

.PHONY: all test view clean

# View waveform
wave: $(VCD)
	$(WAVEFORM_VIEWER) $(VCD) &

# Clean
clean:
	rm -f $(OUTPUT) $(VCD) *.vvp

.PHONY: all test wave clean
