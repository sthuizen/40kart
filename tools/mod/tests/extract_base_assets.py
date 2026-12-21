"""Recover only the original upstream game data from the pinned Linux package."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import sys
import tarfile

base = Path("../stk-assets")
roots = {"library", "models", "music", "sfx", "textures", "tracks", "karts"}


def digest():
    files = sorted((p.relative_to(base).as_posix()
                    for name in roots for p in (base / name).rglob("*") if p.is_file()))
    check = sha256()
    for filename in files:
        check.update(filename.encode("utf-8") + b"\0")
        check.update(sha256((base / filename).read_bytes()).digest())
    return check.hexdigest()


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(digest())
        sys.exit()
    with tarfile.open(sys.argv[1], "r|gz") as archive:
        for item in archive:
            path = PurePosixPath(item.name)
            if not item.isfile() or path.parts[:3] != ("opt", "40kart", "data"):
                continue
            sub = path.relative_to("opt/40kart/data")
            if sub.parts[0] not in roots or (Path("data") / sub.parts[0] / sub.parts[1]).exists():
                continue
            target = base / sub
            if not target.resolve().is_relative_to(base.resolve()):
                raise ValueError(item.name)
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(archive.extractfile(item).read())
    if digest() != "76412b456801903c5a739fe46470f2a26c2978a8aeb6b06efdaac9358408ffe4":
        raise ValueError("Base asset paths or contents differ from r18627")
