"""Cache pinned MIDI rendering dependencies and build the offline synthesizer.

No system packages or desktop preferences are changed. Downloads are verified
and stored under ../.local/music-tools, outside the Git repository.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request

CODE=Path(__file__).resolve().parents[2]
CACHE=CODE.parent/".local/music-tools"
TSF="https://raw.githubusercontent.com/schellingb/TinySoundFont/a3621a19c6504885cd9583e6e26c35bc954fc8ec/"
GS="https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/684543d5e5efaef08d02be50dcda8d552478fa60/"
DEPENDENCIES={
    "tsf.h":(TSF+"tsf.h","70d55963c98f60ebb81518eaa1f25d46888d5180eb5f5289fd6b74ffc177d197"),
    "tml.h":(TSF+"tml.h","93257db259e0efb2ea2037d7157841bec8cb4a2d7986286e43c8090705326546"),
    "TinySoundFont-LICENSE.txt":(TSF+"LICENSE","ef10cb839de73fb6d5d32ea7151979e87809a6df70dc7e7ee8457ae1c9e7aa7e"),
    "GeneralUser-GS.sf2":(GS+"GeneralUser-GS.sf2","9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe"),
    "GeneralUser-GS-LICENSE.txt":(GS+"documentation/LICENSE.txt","7b32efefdf95ce38a043799f0659853ddc00fbaa14d8c50f0aca16b9b8b405be"),
}


def setup():
    CACHE.mkdir(parents=True,exist_ok=True)
    manifest={}
    for name,(url,expected) in DEPENDENCIES.items():
        path=CACHE/name
        if not path.exists():
            print("Downloading",name,flush=True)
            with urllib.request.urlopen(url,timeout=60) as response:
                data=response.read()
            assert hashlib.sha256(data).hexdigest()==expected,(name,"download hash mismatch")
            temporary=path.with_suffix(path.suffix+".part")
            temporary.write_bytes(data)
            temporary.replace(path)
        data=path.read_bytes()
        assert hashlib.sha256(data).hexdigest()==expected,(name,"cache hash mismatch")
        manifest[name]=dict(url=url,sha256=expected,bytes=len(data))
    (CACHE/"dependencies.json").write_text(json.dumps(manifest,indent=2)+"\n")
    binary=CACHE/"render-midi"
    source=CODE/"tools/mod/render_midi.cpp"
    if not binary.exists() or binary.stat().st_mtime<max(source.stat().st_mtime,(CACHE/"tsf.h").stat().st_mtime,(CACHE/"tml.h").stat().st_mtime):
        subprocess.run(["g++","-O2","-std=c++17","-I",str(CACHE),str(source),"-o",str(binary)],check=True)
    print("MIDI renderer ready:",binary)
    print("Instrument bank: GeneralUser GS 2.0.3 by S. Christian Collins")
    return binary


if __name__=="__main__": setup()
