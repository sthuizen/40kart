"""Exercise the graphical Windows client with a disposable profile on CI."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

repo = Path(__file__).resolve().parents[3]
exe = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, APPDATA=tmp, GALLIUM_DRIVER="llvmpipe",
               SUPERTUXKART_DATADIR=str(repo),
               SUPERTUXKART_ASSETS_DIR=str(repo.parent / "stk-assets") + "/")
    for value in ("0", "1"):
        env["FORTYKART_FRAME_TIMING"] = value
        cmd = [str(exe), "--no-sound", "--race-now", "--windowed",
               "--screensize=800x600", "--gfx-preset=2", "--render-driver=opengl",
               "--track=necron_tombway", "--numkarts=8", "--seed=17",
               "--kart=ultramarine_trike", "--profile-time=3", "--log=nocolor",
               "--stdout-dir=" + tmp]
        log = Path(tmp) / "stdout.log"
        log.unlink(missing_ok=True)
        result = subprocess.run(cmd, cwd=exe.parent, env=env, timeout=120,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        text = (log.read_bytes() if log.exists() else result.stdout).decode(errors="replace")
        for line in text.splitlines():
            if any(key in line for key in ("OpenGL renderer", "FrameTiming:", "Average FPS")):
                print(line)
        summaries = re.findall(r"FrameTiming: intervals=[1-9]\d* .*over_50ms_pct=", text)
        if result.returncode or "Average FPS" not in text or len(summaries) != int(value):
            print(text[-3000:])
            raise SystemExit(f"Unexpected Windows race result for timing={value}, exit={result.returncode}")
