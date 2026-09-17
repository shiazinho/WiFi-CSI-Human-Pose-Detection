# WiFi CSI Human Pose Detection — v2

[![CI](https://github.com/euaziel/WiFi-CSI-Human-Pose-Detection/actions/workflows/ci.yml/badge.svg)](https://github.com/euaziel/WiFi-CSI-Human-Pose-Detection/actions)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)

An open research project by **Euaziel** for turning WiFi Channel State
Information (CSI) into reproducible signal features for human sensing.

The v2 foundation focuses on what can be verified without special hardware:
strict CSI data contracts, an ESP32 binary-frame parser, phase sanitization,
deterministic feature extraction, and explainable temporal presence estimates.
It does not pretend that a presence score is a trained 17-keypoint pose model.

## What is implemented

| Area | v2 status |
| --- | --- |
| CSI frame model | Implemented with shape, finiteness, and physical-value validation |
| ESP32 binary input | Implemented for the repository's documented I/Q frame layout |
| Phase processing | Implemented with unwrap, reference normalization, and linear detrending |
| Features | Implemented: amplitude statistics, phase slope/residuals, antenna correlation |
| Presence | Implemented as a bounded temporal motion estimate |
| Human pose | Not yet claimed; needs a calibrated dataset and trained model |
| Live hardware capture | Adapter boundary exists; physical hardware validation is pending |

## Quick start

Requirements: Python 3.10+ and NumPy. The smallest development install is:

```bash
python -m venv .venv
# Windows PowerShell
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -e ".[dev]"
```

Run the v2 tests:

```bash
python -m pytest v2/tests -q
```

Parse an ESP32 frame represented as hexadecimal bytes:

```bash
python -m wifi_csi_v2 parse-hex <hex-payload>
```

The package is intentionally not dependent on a database, cloud service, or
camera. Capture adapters can feed `CSIFrame` into `CSIPipeline`:

```python
from wifi_csi_v2 import CSIPipeline, ESP32BinaryParser

frame = ESP32BinaryParser().parse(payload)
pipeline = CSIPipeline()
features = pipeline.extract_features(frame)
presence = pipeline.update(frame)
print(presence.present, presence.confidence)
```

## Repository map

```text
v2/src/wifi_csi_v2/    Canonical v2 Python package
v2/tests/              Focused v2 unit tests
docs/v2-architecture.md
firmware/              ESP32 capture material and notes
v1/                    Legacy Python implementation kept for reference
rust-port/             Experimental Rust port; not the v2 public API
ui/                    Earlier visualization material
references/            Research and prototype references
```

## Data and hardware boundaries

CSI is not the same as RSSI. A normal WiFi scan generally does not expose the
per-subcarrier I/Q values needed by this project. The parser currently targets
the binary ESP32 frame documented in `v2/src/wifi_csi_v2/parser.py` and the
firmware notes. Intel/Atheros and other NIC formats require separate adapters.

The committed tests use deterministic in-memory frames. They are not a claim
of real-world accuracy. Before using this project for safety, healthcare,
security, or accessibility decisions, collect representative data, calibrate
the room, compare against ground truth, and report false positives and false
negatives.

## Development guidance

- Keep capture, transport parsing, signal processing, and inference separate.
- Reject malformed or incomplete data at the boundary; never generate a random
  fallback for missing hardware input.
- Add a deterministic test for every new parser or signal transformation.
- Label synthetic data as synthetic and keep it out of accuracy claims.
- Record hardware, channel, bandwidth, sampling rate, room geometry, and model
  version alongside experiments.
- Treat pose inference, vital-sign estimation, and through-wall performance as
  separate claims that each need their own evidence.

See [the v2 architecture note](docs/v2-architecture.md) and
[CONTRIBUTING.md](CONTRIBUTING.md) for the project conventions.

## Roadmap

1. Add capture adapters with explicit transport contracts and replay fixtures.
2. Add a versioned dataset manifest and room-independent evaluation protocol.
3. Integrate a documented, trained pose model behind an inference interface.
4. Validate latency and accuracy on real ESP32 and research-NIC captures.
5. Add an optional API/UI only after the core pipeline has stable evidence.

## Author and license

Created and maintained by [Euaziel](https://github.com/euaziel). Contact:
[euaziell@gmail.com](mailto:euaziell@gmail.com).

Copyright © 2026 Euaziel. Licensed under the GNU General Public License v3.0;
see [LICENSE](LICENSE).
