"""Validate actual OpenAL WAV captures, plus the settings callback/persistence check.

Usage: python tools/mod/check_voice_volume.py /tmp/kart-voice
Expected captures: PREFIX-0.wav, PREFIX-40.wav, PREFIX-80.wav, PREFIX-ui.wav.
Use the OpenAL Soft wave backend and isolated profiles with effects gain zero.
"""
from pathlib import Path
import array
import math
import subprocess
import sys
import xml.etree.ElementTree as ET

prefix = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kart-voice"
measurements = {}
for level in (0, 40, 80, "ui"):
    pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", f"{prefix}-{level}.wav",
        "-ac", "1", "-f", "f32le", "-",
    ])
    samples = array.array("f")
    samples.frombytes(pcm)
    assert samples, f"Empty audio capture for {level}"
    rms = math.sqrt(sum(x * x for x in samples) / len(samples))
    peak = max(abs(x) for x in samples)
    measurements[level] = (rms, peak)
assert measurements[0][1] < 0.0001, "Voice mute still renders audio"
assert measurements[40][0] > 0.004, "Voice missing with effects muted"
ratio = measurements[80][1] / measurements[40][1]
assert 1.95 < ratio < 2.05, f"Voice gain is not linear: ratio {ratio}"
assert measurements[80][1] < 0.95, "Voice output is clipping"
assert measurements["ui"][1] > 0.02, "Settings preview did not render speech"

workspace = Path(__file__).resolve().parents[3]
config = workspace / ".local/voice-ui/supertuxkart/config-0.10/config.xml"
audio = ET.parse(config).getroot().find("Audio")
assert audio.get("voice_numerator") == "75"
assert abs(float(audio.get("voice_volume")) - 0.75) < 0.0001
assert float(audio.get("sfx_volume")) == 0
log = (workspace / "logs/voice-volume-ui.log").read_text()
for event in ("Mute: 0.000000", "Slider: 0.750000", "Test voice button"):
    assert event in log
assert "Position called on non-positional" not in log
print("PASS: rendered speech with effects at zero; mute; 40/80 gain ratio; no clipping")
print("PASS: actual settings callbacks, Test voice output, saved 75% preference")
for level, (rms, peak) in measurements.items():
    print(f"  {str(level):>2}: RMS {rms:.6f}, peak {peak:.6f}")
