# Acoustic Sensor Fusion Transcriber

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/beriox/acoustic-sensor-fusion-transcriber/blob/main/Acoustic_Sensor_Fusion_Transcriber_Colab.ipynb)

A privacy-first, local audio-processing prototype for multi-microphone recordings in reverberant and high-density acoustic environments. After dependencies and the speech model are downloaded, audio is processed locally without sending it to a transcription API. The Google Colab notebook uses a hosted runtime, so uploaded audio is transferred to Google; do not use it for sensitive recordings.

Copyright (C) 2026 Stefano Beriozza — Licensed under AGPL-3.0. For commercial licensing, institutional partnerships, or custom integrations, please reach out via [LinkedIn](https://www.linkedin.com/in/beriox) or open a GitHub issue.

## Key Features & Use Cases
- **Local Processing**: Recordings are processed on the machine running the pipeline; after setup, the pipeline can run without a network connection.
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

### Reference environment

The following versions are installed in the development environment used for the current smoke checks:

| Component | Version |
| --- | --- |
| Python | 3.14.2 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| SoundFile | 0.14.0 |
| librosa | 1.0.1 |
| faster-whisper | 1.2.1 |

These are reference versions, not pins: `requirements.txt` currently allows pip to install newer releases. The checks so far cover imports, notebook code syntax, and the default audio filter; a complete transcription run has not yet been verified.

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. Put at least two WAV files named `mic1_center.wav` and `mic2_left.wav` in the repository directory (optionally `mic3_right.wav` too), then run:

```bash
python main.py
```

The script writes `master_clean.wav` and `transcript.json` under `./output`. It does not currently accept command-line arguments. `faster-whisper` downloads its `base` model on first use; subsequent runs can use the cached model.