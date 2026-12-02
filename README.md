# FPGA protocol analyser and streaming validation engine

This is the hardware receiver, decoder and monitor for the packet stream from [`stm32-fpga-validation-platform`](https://github.com/midulanmathi/stm32-fpga-validation-platform). Stage 1 builds the device that emits the frames. Stage 2 builds the hardware that receives, checks and accounts for them.

## Why

A UART receiver decodes characters, not application packets. Packet logic handles framing, sequencing and checksum verification. I start with a testbench for that logic, then move to the board.

## Subsystem

The design splits the receive path into four blocks:

| stage | responsibility |
|---|---|
| `rtl/uart_rx.sv` | input synchroniser, baud timing, deserialisation |
| `rtl/packet_decoder.sv` | frame sync, sequence extraction, CRC-8/SMBUS check |
| `rtl/stream_fifo.sv` | 16-entry synchronous FIFO, ready/valid, overflow policy |
| `rtl/protocol_monitor.sv` | error counters, gap detection, timestamping |

## Design decisions

Without flow control, the incoming UART byte stream cannot pause when the FIFO fills. The FIFO drops the newest arrival and increments an overflow counter. The testbench must check both the drop and the counter increment.

The decoder compares each sequence number with the previous one. Gaps and duplicates have separate counters, so the monitor reports a lost frame instead of silently renumbering the stream.

## Verification

Use an independent Python model of the frame format to drive the cocotb testbench in `tb/`. The DUT's logic should not define its own stimulus.

Test cases:

- baud mismatch within and outside tolerance
- framing errors and mid-frame break
- FIFO fill, overflow and drop-newest assertion
- sequence gap and duplicate injection
- CRC corruption at every bit position

Simulation commands:

```
python -m venv .venv && . .venv/bin/activate
pip install -r tests/requirements.txt
make sim
```

## Roadmap

- [ ] Build the UART receiver and packet decoder with CRC verification.
- [ ] Add the drop-newest FIFO and overflow counter, then the protocol monitor.
- [ ] Run the full cocotb regression.

On MAX 10, the hardware target is Quartus fit and timing closure at 100 MHz, with measurements for resource use, slack, maximum sustainable rate and latency.
