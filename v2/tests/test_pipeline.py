import struct
from datetime import datetime, timezone

import numpy as np
import pytest
from wifi_csi_v2.models import CSIFrame, ModelValidationError
from wifi_csi_v2.parser import CSIParseError, ESP32BinaryParser
from wifi_csi_v2.pipeline import CSIPipeline


def make_frame(amplitude: float = 1.0) -> CSIFrame:
    return CSIFrame(
        amplitude=np.full((2, 4), amplitude),
        phase=np.zeros((2, 4)),
        timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        frequency_hz=2.4e9,
        bandwidth_hz=20e6,
        snr_db=15,
    )


def test_frame_contract_rejects_mismatched_shapes():
    with pytest.raises(ModelValidationError):
        CSIFrame(np.ones((1, 2)), np.ones((1, 3)), make_frame().timestamp, 1, 1, 1)


def test_binary_parser_decodes_iq_and_metadata():
    header = struct.pack("<IBBHIIBB2x", ESP32BinaryParser.MAGIC, 7, 1, 2, 2412, 9, 70, 90)
    frame = ESP32BinaryParser().parse(header + bytes([3, 4, 0, 5]))
    assert frame.amplitude.shape == (1, 2)
    np.testing.assert_allclose(frame.amplitude, [[5.0, 5.0]])
    assert frame.metadata["node_id"] == 7
    assert frame.snr_db == -20


def test_binary_parser_rejects_trailing_bytes():
    with pytest.raises(CSIParseError):
        ESP32BinaryParser().parse(b"\x00" * 21)


def test_pipeline_is_deterministic_and_reports_motion():
    pipeline = CSIPipeline()
    first = pipeline.update(make_frame())
    second = pipeline.update(make_frame(1.4))
    features = pipeline.extract_features(make_frame())
    assert first.present is False
    assert second.present is True
    assert second.confidence == second.motion_score
    np.testing.assert_allclose(features.phase_slope, np.zeros(2))
