# FPGA protocol analyser and streaming validation engine

Hardware receiver, decoder and monitor for the packet stream produced by
[`stm32-fpga-validation-platform`](https://github.com/midulanmathi/stm32-fpga-validation-platform).

This is the second stage of that project. Stage 1 builds the device that emits the
frames; this repo builds the hardware that receives, checks and accounts for them.

## Why

A UART receiver on its own decodes characters, not application packets. Framing,
sequencing and checksum verification are separate logic and are the part worth
getting right. This repo exists to build that logic against a testbench first,
then against the real board.

## Subsystem

| stage | responsibility |
|---|---|
| `rtl/uart_rx.sv` | input synchroniser, baud timing, deserialisation |
| `rtl/packet_decoder.sv` | frame sync, sequence extraction, CRC-8/SMBUS check |
| `rtl/stream_fifo.sv` | 16-entry synchronous FIFO, ready/valid, overflow policy |
| `rtl/protocol_monitor.sv` | error counters, gap detection, timestamping |

## Design decisions

**Overflow policy: drop-newest.** An incoming UART byte stream cannot be paused
when the FIFO fills unless flow control is added, so the FIFO drops the newest
arrival and increments an overflow counter. The behaviour is asserted by the
testbench rather than left implicit.

**Sequence gaps are counted, not inferred.** The decoder compares each sequence
number against the previous one. Gaps and duplicates each have their own counter,
so a lost frame is reported instead of being silently renumbered.

## Verification

`tb/` holds a cocotb testbench driven by an independent Python model of the frame
format, so stimulus does not come from the DUT's own assumptions. Coverage:

- baud mismatch within and outside tolerance
- framing errors and mid-frame break
- FIFO fill, overflow and drop-newest assertion
- sequence gap and duplicate injection
- CRC corruption at every bit position

Run:

```
python -m venv .venv && . .venv/bin/activate
pip install -r tests/requirements.txt
make sim
```

## Status

- [ ] UART receiver
- [ ] Packet decoder with CRC verification
- [ ] FIFO with drop-newest overflow and counter
- [ ] Protocol monitor
- [ ] cocotb testbench and full regression
- [ ] Quartus fit, timing closure at 100 MHz on MAX 10
- [ ] Measured resource use, slack, max sustainable rate and latency
