# Copyright (C) 2026 Stefano Beriozza
# SPDX-License-Identifier: AGPL-3.0-or-later

# Python MVP Prototype (Cross-Correlation Sync & Dugan Auto-Mixer)
import json
import os
import numpy as np
import scipy.signal as signal
import soundfile as sf
import librosa
from faster_whisper import WhisperModel

def load_mono_16k(file_path: str) -> np.ndarray:
    """
    Loads an audio file, converts it to mono, and resamples to 16,000 Hz.
    """
    audio, sr = librosa.load(file_path, sr=16000, mono=True)
    return audio

def align_tracks(reference: np.ndarray, target: np.ndarray) -> np.ndarray:
    """
    Aligns target track to reference track using FFT cross-correlation peak detection.
    """
    # Compute cross-correlation using FFT
    correlation = signal.correlate(reference, target, mode='full', method='fft')
    lags = signal.correlation_lags(len(reference), len(target), mode='full')
    
    # Find lag corresponding to peak correlation
    optimal_lag = lags[np.argmax(correlation)]
    
    # Shift target signal based on lag
    if optimal_lag > 0:
        aligned_target = np.pad(target, (optimal_lag, 0))[:len(reference)]
    elif optimal_lag < 0:
        aligned_target = target[abs(optimal_lag):]
        aligned_target = np.pad(aligned_target, (0, len(reference) - len(aligned_target)))
    else:
        aligned_target = target
        
    # Ensure exact length matching
    if len(aligned_target) < len(reference):
        aligned_target = np.pad(aligned_target, (0, len(reference) - len(aligned_target)))
    else:
        aligned_target = aligned_target[:len(reference)]
        
    return aligned_target

def bandpass_voice(audio: np.ndarray, sr: int = 16000, lowcut: float = 80.0, highcut: float = 7900.0) -> np.ndarray:
    """
    Applies a Butterworth bandpass filter to isolate human vocal frequencies (80 Hz - 7.9 kHz).
    """
    nyquist = 0.5 * sr
    low = lowcut / nyquist
    high = highcut / nyquist
    b, a = signal.butter(4, [low, high], btype='band')
    filtered_audio = signal.filtfilt(b, a, audio)
    return filtered_audio

def dugan_auto_mix(tracks: list[np.ndarray], sr: int = 16000, frame_duration_ms: int = 50) -> np.ndarray:
    """
    Performs Dugan-style dynamic auto-mixing across synchronized audio channels.
    Selects the dominant audio frame based on vocal-band Signal-to-Noise Ratio (SNR).
    """
    num_tracks = len(tracks)
    min_length = min(len(t) for t in tracks)
    frame_size = int(sr * (frame_duration_ms / 1000.0))
    num_frames = min_length // frame_size
    
    mixed_output = np.zeros(min_length, dtype=np.float32)
    
    for f in range(num_frames):
        start_idx = f * frame_size
        end_idx = start_idx + frame_size
        
        frame_energies = []
        for track_idx in range(num_tracks):
            frame = tracks[track_idx][start_idx:end_idx]
            # Calculate RMS energy for frame
            energy = np.sqrt(np.mean(frame**2) + 1e-12)
            frame_energies.append(energy)
            
        total_energy = sum(frame_energies)
        
        # Determine weighting / gain per channel
        if total_energy > 1e-4:
            gains = [e / total_energy for e in frame_energies]
        else:
            gains = [1.0 / num_tracks] * num_tracks
            
        # Crossfade mixed frame
        for track_idx in range(num_tracks):
            mixed_output[start_idx:end_idx] += tracks[track_idx][start_idx:end_idx] * gains[track_idx]
            
    return mixed_output

def run_pipeline(audio_files: list[str], output_dir: str = "./output"):
    """
    Runs the complete offline processing pipeline: Load -> Align -> Filter -> Auto-Mix -> STT -> Export.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    print("Loading audio tracks...")
    loaded_tracks = [load_mono_16k(f) for f in audio_files]
    
    reference_track = loaded_tracks[0]
    aligned_tracks = [reference_track]
    
    print("Aligning asynchronous tracks via cross-correlation...")
    for idx, target in enumerate(loaded_tracks[1:], start=2):
        print(f"Aligning track {idx} to reference...")
        aligned = align_tracks(reference_track, target)
        aligned_tracks.append(aligned)
        
    print("Applying bandpass filtering (80Hz - 8kHz)...")
    filtered_tracks = [bandpass_voice(track) for track in aligned_tracks]
    
    print("Running Dugan-style auto-mixing...")
    master_clean = dugan_auto_mix(filtered_tracks)
    
    clean_wav_path = os.path.join(output_dir, "master_clean.wav")
    sf.write(clean_wav_path, master_clean, 16000)
    print(f"Exported clean master audio to: {clean_wav_path}")
    
    print("Running local speech-to-text with faster-whisper...")
    # Initialize faster-whisper model (using int8 quantization for high efficiency)
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(clean_wav_path, beam_size=5)
    
    transcript_data = []
    print("\n--- Transcript Output ---")
    for segment in segments:
        entry = {
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": segment.text.strip()
        }
        transcript_data.append(entry)
        print(f"[{entry['start']}s - {entry['end']}s] {entry['text']}")
        
    json_path = os.path.join(output_dir, "transcript.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "language": info.language,
            "duration": round(info.duration, 2),
            "segments": transcript_data
        }, f, indent=2, ensure_ascii=False)
        
    print(f"\nSaved structured transcript metadata to: {json_path}")

if __name__ == "__main__":
    # Example usage with mock input files
    sample_files = ["mic1_center.wav", "mic2_left.wav", "mic3_right.wav"]
    
    # Check if files exist prior to execution
    existing_files = [f for f in sample_files if os.path.exists(f)]
    
    if len(existing_files) >= 2:
        run_pipeline(existing_files)
    else:
        print("Please provide at least 2 valid audio file paths to run the pipeline.")