"""Small, deterministic CSI feature pipeline for v2."""

from collections import deque
from dataclasses import dataclass

import numpy as np

from .models import CSIFrame, FeatureVector, PresenceEstimate


@dataclass(frozen=True)
class PipelineConfig:
    """Runtime parameters with explicit, reproducible defaults."""

    history_size: int = 32
    presence_threshold: float = 0.18
    phase_reference: int = 0

    def __post_init__(self) -> None:
        if self.history_size < 2:
            raise ValueError("history_size must be at least 2")
        if self.presence_threshold < 0:
            raise ValueError("presence_threshold cannot be negative")


class CSIPipeline:
    """Convert CSI frames into explainable features and presence estimates."""

    def __init__(self, config: PipelineConfig | None = None) -> None:
        self.config = config or PipelineConfig()
        self._history: deque[np.ndarray] = deque(maxlen=self.config.history_size)

    def extract_features(self, frame: CSIFrame) -> FeatureVector:
        phase = self._sanitize_phase(frame.phase)
        has_variation = np.all(frame.amplitude.std(axis=1) > 0)
        correlation = (
            np.corrcoef(frame.amplitude)
            if frame.antennas > 1 and has_variation
            else np.eye(frame.antennas)
        )
        correlation = np.nan_to_num(correlation, nan=0.0)
        return FeatureVector(
            amplitude_mean=frame.amplitude.mean(axis=0),
            amplitude_std=frame.amplitude.std(axis=0),
            phase_slope=phase[:, -1] - phase[:, 0],
            phase_residual_std=phase.std(axis=1),
            correlation=correlation,
            timestamp=frame.timestamp,
        )

    def update(self, frame: CSIFrame) -> PresenceEstimate:
        baseline = frame.amplitude.mean(axis=0)
        self._history.append(baseline)
        if len(self._history) < 2:
            score = 0.0
        else:
            history = np.asarray(self._history)
            scale = np.mean(np.abs(history)) + 1e-12
            score = float(np.mean(np.abs(np.diff(history[-2:], axis=0))) / scale)
        confidence = float(np.clip(score, 0.0, 1.0))
        return PresenceEstimate(
            present=confidence >= self.config.presence_threshold and len(self._history) >= 2,
            confidence=confidence,
            motion_score=score,
            frames_seen=len(self._history),
            timestamp=frame.timestamp,
        )

    def _sanitize_phase(self, phase: np.ndarray) -> np.ndarray:
        unwrapped = np.unwrap(phase, axis=1)
        x = np.arange(unwrapped.shape[1], dtype=np.float64)
        centered = unwrapped - unwrapped[:, :1]
        if centered.shape[1] > 1:
            slopes = np.polyfit(x, centered.T, 1)[0]
            centered = centered - slopes[:, None] * x
        reference = self.config.phase_reference % centered.shape[0]
        return centered - centered[reference : reference + 1]
