"""Reliable, hardware-agnostic CSI processing primitives for v2."""

__version__ = "2.0.0a1"
__author__ = "Euaziel"
__email__ = "euaziell@gmail.com"

from .models import CSIFrame, FeatureVector, PresenceEstimate
from .parser import CSIParseError, ESP32BinaryParser
from .pipeline import CSIPipeline, PipelineConfig

__all__ = [
    "CSIFrame",
    "FeatureVector",
    "PresenceEstimate",
    "ESP32BinaryParser",
    "CSIParseError",
    "CSIPipeline",
    "PipelineConfig",
]
