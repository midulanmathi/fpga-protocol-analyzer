"""Independent model of the frame format in docs/packet-format.md.

Written from the spec, not from the RTL. Its job is to generate and judge
frames so the hardware under test never gets to define its own truth.
"""
from __future__ import annotations

SYNC = 0xAA
FRAME = 6


def crc8(data: bytes) -> int:
    """CRC-8/SMBUS: poly 0x07, init 0x00, no reflection, no final xor."""
    crc = 0x00
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def frame(seq: int, sample: int) -> bytes:
    body = bytes((SYNC,)) + (seq & 0xFFFF).to_bytes(2, "little") + (sample & 0xFFFF).to_bytes(2, "little")
    return body + bytes((crc8(body),))


def parse(raw: bytes) -> tuple[int, int, int] | None:
    """Return (seq, sample, channel) or None when the frame is malformed."""
    if len(raw) != FRAME or raw[0] != SYNC:
        return None
    if crc8(raw[:5]) != raw[5]:
        return None
    seq = int.from_bytes(raw[1:3], "little")
    sample_raw = int.from_bytes(raw[3:5], "little")
    return seq, sample_raw & 0x0FFF, (sample_raw >> 12) & 0x03


def channel_of(sample: int, channel: int) -> int:
    """Compose the sample field once channel allocation ships."""
    return ((channel & 0x03) << 12) | (sample & 0x0FFF)
