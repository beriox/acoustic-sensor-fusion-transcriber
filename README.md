# Acoustic Sensor Fusion Transcriber

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/beriox/acoustic-sensor-fusion-transcriber/blob/main/Acoustic_Sensor_Fusion_Transcriber_Colab.ipynb)

A privacy-first, 100% local and offline multi-speaker transcription and diarization engine. Designed for multi-microphone setups in reverberant and high-density acoustic environments without relying on third-party cloud APIs.

Copyright (C) 2026 Stefano Beriozza — Licensed under AGPL-3.0. For commercial licensing, institutional partnerships, or custom integrations, please reach out via [LinkedIn](https://www.linkedin.com/in/beriox) or open a GitHub issue.

## Key Features & Use Cases
- **100% Offline & Private**: Zero data egress—ideal for air-gapped clinical, civic, and enterprise workflows.
- **Asynchronous Sync**: Time-aligns multi-device recordings automatically via FFT cross-correlation.
- **Smart Auto-Mixing**: Dugan-style SNR auto-mixing to prevent comb filtering and acoustic interference.
- **5-Stage Pipeline**: Modular architecture spanning VAD, Sync, Signal Separation, Diarization/STT, and Semantic Tagging.
- **Local Edge AI Integration**: Directly interfaces with local Small Language Models (e.g., Nemotron via Ollama) for real-time entity extraction and post-processing.

## System Architecture
1. **Ingestion & VAD**: Audio normalization to 16kHz Mono + Silero VAD segmentation.
2. **Synchronization**: Cross-correlation peak detection & pitch-preserved drift correction.
3. **Denoising & DSP**: Vocal bandpass filtering (80Hz - 8kHz) + deep noise suppression.
4. **Diarization & STT**: Multi-speaker labeling via `pyannote.audio` + `faster-whisper`.
5. **Semantic Processing**: Structured JSON metadata output + local SLM transcript enrichment.

## Quickstart

Clone the repository and install its dependencies in a virtual environment:

```bash
git clone https://github.com/beriox/acoustic-sensor-fusion-transcriber.git
cd acoustic-sensor-fusion-transcriber
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. Put at least two WAV files named `mic1_center.wav` and `mic2_left.wav` in the repository directory (optionally `mic3_right.wav` too), then run:

```bash
python main.py
```

The script writes `master_clean.wav` and `transcript.json` under `./output`. It does not currently accept command-line arguments. `faster-whisper` downloads its `base` model on first use; subsequent runs can use the cached model.