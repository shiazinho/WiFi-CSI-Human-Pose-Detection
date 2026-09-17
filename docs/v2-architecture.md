# v2 architecture

The v2 path is deliberately small and testable. It is the stable foundation for
future pose models, rather than a claim that a pose model can be inferred from
RSSI alone.

```text
capture (ESP32 / research NIC)
        |
        v
transport parser -> CSIFrame -> phase sanitization -> FeatureVector
                                      |
                                      +-> temporal baseline -> PresenceEstimate
```

## Contracts

- `CSIFrame` contains finite antenna-by-subcarrier amplitude and phase matrices.
- `ESP32BinaryParser` accepts exactly one documented binary frame and rejects
  invalid dimensions, magic values, truncation, and trailing bytes.
- `CSIPipeline` is deterministic for the same input sequence. It does not create
  synthetic samples and does not silently fall back to random data.
- `PresenceEstimate` is an explainable motion signal, not a human-pose label.

Pose estimation requires a trained model, a calibrated capture setup, and a
dataset with ground-truth labels. Those components remain explicit future work.
