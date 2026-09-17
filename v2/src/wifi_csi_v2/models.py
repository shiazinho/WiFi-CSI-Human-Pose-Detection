"""Typed data contracts shared by capture, processing and consumers."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping

import numpy as np


class ModelValidationError(ValueError):
    """Raised when a CSI data contract is invalid."""


@dataclass(frozen=True)
class CSIFrame:
    """One CSI measurement, represented as antenna x subcarrier matrices."""

    amplitude: np.ndarray
    phase: np.ndarray
    timestamp: datetime
    frequency_hz: float
    bandwidth_hz: float
    snr_db: float
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        amplitude = np.asarray(self.amplitude, dtype=np.float64)
        phase = np.asarray(self.phase, dtype=np.float64)
        if amplitude.ndim != 2 or phase.ndim != 2:
            raise ModelValidationError("amplitude and phase must be 2-D matrices")
        if amplitude.shape != phase.shape:
            raise ModelValidationError("amplitude and phase shapes must match")
        if not amplitude.size or not np.isfinite(amplitude).all() or not np.isfinite(phase).all():
            raise ModelValidationError("CSI matrices must be finite and non-empty")
        if (amplitude < 0).any():
            raise ModelValidationError("amplitude values cannot be negative")
        if self.frequency_hz <= 0 or self.bandwidth_hz <= 0:
            raise ModelValidationError("frequency and bandwidth must be positive")
        if self.timestamp.tzinfo is None:
            object.__setattr__(self, "timestamp", self.timestamp.replace(tzinfo=timezone.utc))
        object.__setattr__(self, "amplitude", amplitude)
        object.__setattr__(self, "phase", phase)

    @property
    def antennas(self) -> int:
        return self.amplitude.shape[0]

    @property
    def subcarriers(self) -> int:
        return self.amplitude.shape[1]


@dataclass(frozen=True)
class FeatureVector:
    """Deterministic features generated from a single CSI frame."""

    amplitude_mean: np.ndarray
    amplitude_std: np.ndarray
    phase_slope: np.ndarray
    phase_residual_std: np.ndarray
    correlation: np.ndarray
    timestamp: datetime


@dataclass(frozen=True)
class PresenceEstimate:
    """Explainable presence estimate based on temporal CSI variation."""

    present: bool
    confidence: float
    motion_score: float
    frames_seen: int
    timestamp: datetime
