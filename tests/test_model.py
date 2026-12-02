"""Tests for the frame model itself.

A model that is wrong is worse than no model, so it gets pinned before it is
used to judge anything else.
"""

import pytest

from tests import model


def test_crc_matches_the_documented_check_value():
    assert model.crc8(b"123456789") == 0xF4


def test_frame_layout_is_the_documented_layout():
    raw = model.frame(0x0102, 0x0304)
    assert raw[0] == model.SYNC
    assert raw[1:3] == b"\x02\x01"      # little-endian sequence
    assert raw[3:5] == b"\x04\x03"      # little-endian sample
    assert raw[5] == model.crc8(raw[:5])


def test_round_trip():
    assert model.parse(model.frame(7, 1234)) == (7, 1234, 0)


def test_every_single_bit_flip_is_caught():
    good = model.frame(42, 0x0ABC)
    for bit in range(len(good) * 8):
        bad = bytearray(good)
        bad[bit // 8] ^= 1 << (bit % 8)
        assert model.parse(bytes(bad)) is None, f"bit {bit} slipped through"


def test_channel_does_not_disturb_the_sample():
    raw = model.frame(1, model.channel_of(0x0ABC, 3))
    seq, sample, channel = model.parse(raw)
    assert (seq, sample, channel) == (1, 0x0ABC, 3)


@pytest.mark.parametrize("raw", [b"", b"\xaa", b"\xaa" * 5, b"\xaa" * 7])
def test_short_and_long_frames_are_rejected(raw):
    assert model.parse(raw) is None


def test_wrong_sync_is_rejected():
    raw = bytearray(model.frame(1, 1))
    raw[0] = 0x55
    assert model.parse(bytes(raw)) is None
