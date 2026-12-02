lint:
	@verilator --lint-only -Wall rtl/*.sv

sim:
	pytest tests -q

.PHONY: lint sim
