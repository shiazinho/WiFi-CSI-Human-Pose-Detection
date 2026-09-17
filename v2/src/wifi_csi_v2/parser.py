"""Parsers for documented CSI transport formats."""

import struct
from datetime import datetime, timezone

import numpy as np

from .models import CSIFrame


class CSIParseError(ValueError):
    """Raised when a transport frame cannot be parsed safely."""


class ESP32BinaryParser:
    """Parse the ESP32 binary frame used by the repository firmware.

    Layout (little-endian): magic ``u32``, node ``u8``, antennas ``u8``,
    subcarriers ``u16``, frequency in MHz ``u32``, sequence ``u32``, RSSI
    ``i8``, noise floor ``i8``, reserved ``u16``, then signed I/Q byte pairs.
    """

    MAGIC = 0xC5110001
    HEADER = struct.Struct("<IBBHIIBB2x")

    def parse(self, payload: bytes, *, timestamp: datetime | None = None) -> CSIFrame:
        if len(payload) < self.HEADER.size:
            raise CSIParseError(f"frame is shorter than {self.HEADER.size} bytes")
        fields = self.HEADER.unpack_from(payload)
        magic, node, antennas, subcarriers, freq_mhz, sequence, rssi, noise = fields
        if magic != self.MAGIC:
            raise CSIParseError(f"invalid magic 0x{magic:08x}")
        if not antennas or not subcarriers:
            raise CSIParseError("frame dimensions must be positive")
        count = antennas * subcarriers
        expected = self.HEADER.size + count * 2
        if len(payload) != expected:
            raise CSIParseError(f"expected {expected} bytes, received {len(payload)}")
        iq = np.frombuffer(payload, dtype=np.int8, offset=self.HEADER.size, count=count * 2)
        complex_iq = iq[0::2].astype(np.float64) + 1j * iq[1::2].astype(np.float64)
        complex_iq = complex_iq.reshape(antennas, subcarriers)
        return CSIFrame(
            amplitude=np.abs(complex_iq),
            phase=np.angle(complex_iq),
            timestamp=timestamp or datetime.now(timezone.utc),
            frequency_hz=freq_mhz * 1_000_000.0,
            bandwidth_hz=self._bandwidth_for(subcarriers),
            snr_db=float(rssi - noise),
            metadata={"source": "esp32_binary", "node_id": node, "sequence": sequence},
        )

    @staticmethod
    def _bandwidth_for(subcarriers: int) -> float:
        if subcarriers <= 56:
            return 20_000_000.0
        if subcarriers <= 114:
            return 40_000_000.0
        if subcarriers <= 242:
            return 80_000_000.0
        return 160_000_000.0
