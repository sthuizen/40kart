"""Recover only the original upstream game data from the pinned Linux package."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import sys
import tarfile

base = Path("../stk-assets")
roots = {"library", "models", "music", "sfx", "textures", "tracks", "karts"}


def open_payload(package):
    # The pinned Debian package is an ar file. 7-Zip on Windows can
    # transparently descend through the gzip member and skip its filename.
    if package.read(8) != b"!<arch>\n":
        raise ValueError("Not an ar archive")
    while header := package.read(60):
        if len(header) != 60 or header[58:] != b"`\n":
            raise ValueError("Bad ar member header")
        if header[:16].strip().rstrip(b"/") == b"data.tar.gz":
            return tarfile.open(fileobj=package, mode="r|gz")
        size = int(header[48:58])
        package.seek(size + size % 2, 1)
    raise ValueError("Missing data.tar.gz")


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
    with open(sys.argv[1], "rb") as package, open_payload(package) as archive:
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
