# Common Makefile settings for test directories

# Include the project-wide common settings
include $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/../..)/common.mk

# Define test-specific variables
IVERILOG ?= iverilog
VVP ?= vvp
WAVEFORM_VIEWER ?= gtkwave

# Common rules for test compilation (to be extended by specific test directories)
%.test: %.v $(TEST_DEPS) $(PDK_CELLS)
	$(IVERILOG) $(IVERILOG_FLAGS) -o $@ $< $(filter-out $<, $^)

# Common rules for test execution
test-%: %.test
	@echo "Running $* tests..."
	@$(VVP) $< || (echo "ERROR: $* tests failed!" && exit 1)
	@echo "$* tests passed successfully!"

# Common rule for viewing waveforms
wave-%: %.vcd
	$(WAVEFORM_VIEWER) $< &

# Generic clean rule
clean:
	@echo "Cleaning test artifacts..."
	@rm -f *.test *.vcd
