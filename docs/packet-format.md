# Frame format

Normative reference for both repositories. If the RTL, the firmware encoder and the Python decoder disagree, this file is what they disagree with.

## Frame

Six bytes, fixed.

| offset | field | width | value |
|---|---|---|---|
| 0 | sync | 1 byte | `0xAA` |
| 1–2 | sequence | 2 bytes | unsigned, little-endian |
| 3–4 | sample | 2 bytes | unsigned, little-endian |
| 5 | CRC | 1 byte | CRC-8/SMBUS over bytes 0–4 |

No length field, no delimiters, no escaping. Six bytes is the whole frame; a receiver that needs a seventh has desynchronised.

## CRC

CRC-8/SMBUS. Polynomial `0x07`, init `0x00`, no input reflection, no output reflection, final XOR `0x00`. Check value for ASCII `123456789` is `0xF4`.

The sync byte is inside the CRC, so a false `0xAA` inside payload data fails the check rather than being accepted as a frame start.

## Sample field

Currently an unrestricted 16-bit value. The ADC produces 12 bits, so bits 15–12 are spare and are allocated before multi-channel acquisition ships:

| bits | meaning |
|---|---|
| 15–14 | flags, currently unused |
| 13–12 | channel, 0–3 |
| 11–0 | ADC sample |

Until the encoder sets those bits, a decoder must not validate them. Once it does, frame size still does not change.

## Sequence

Modulo 65536. Gaps and duplicates are counted separately:

- delta `0` duplicate
- delta `1` expected
- delta `2…32767` forward with `delta-1` lost
- delta `≥32768` stale or ambiguous

The half-range assumption breaks across a device reset, so resets get their own counter rather than being reported as 32768 lost frames.

## Receiver rules

1. Synchroniser on the sync byte, two flop stages, no logic on the raw pin.
2. A frame is only valid when the CRC matches. A failed CRC consumes the sync byte and the receiver re-enters the hunt one byte later, so a genuine frame starting mid-corruption is still found.
3. Overflow policy is drop-newest. A UART byte stream cannot be backpressured without flow control, so the FIFO drops the incoming byte and increments a counter. Losing the newest data is recoverable; silently overwriting the oldest confuses every downstream timestamp.
4. Framing error, break and overrun each have their own counter. Do not fold them into the CRC count.

## What violates this file

- Changing the CRC parameters without regenerating the check value test
- Adding fields without bumping something a decoder can detect
- Treating the sample as 16 free bits after channel allocation lands
- Assuming bytes arrive one frame per read
