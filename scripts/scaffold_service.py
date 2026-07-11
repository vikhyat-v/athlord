"""Create a new Athlord service by copying the reference `_template` service.

Copies `services/_template` to `services/<name>`, rewriting the package name from
`service_template` to the new package. Use this when adding a bounded context that is not yet
in `service_catalog.CATALOG`; add it to the catalog afterward so docs stay in sync.

Usage:
    python scripts/scaffold_service.py <service-name>
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVICES = ROOT / "services"
TEMPLATE = SERVICES / "_template"


def scaffold(name: str) -> Path:
    """Create a new service named ``name`` from the template.

    Args:
        name: Hyphenated service name (e.g. ``agent-vision``).

    Returns:
        Path to the created service directory.

    Raises:
        FileExistsError: If the service already exists.
    """

    dest = SERVICES / name
    if dest.exists():
        raise FileExistsError(f"service already exists: {dest}")

    new_pkg = name.replace("-", "_")
    shutil.copytree(TEMPLATE, dest)

    old_src = dest / "src" / "service_template"
    new_src = dest / "src" / new_pkg
    old_src.rename(new_src)

    for path in list(dest.rglob("*.py")) + list(dest.rglob("*.toml")) + [dest / "README.md", dest / "Dockerfile"]:
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            text = text.replace("service_template", new_pkg).replace("service-template", name)
            path.write_text(text, encoding="utf-8")

    return dest


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    dest = scaffold(argv[1])
    print(f"Created {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
