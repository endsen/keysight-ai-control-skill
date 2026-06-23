from __future__ import annotations

import sys
from pathlib import Path


def add_sibling_project_paths(base_dir: Path, awg_project: str, mso_project: str) -> None:
    for project in (awg_project, mso_project):
        src = (base_dir / project / "src").resolve()
        if str(src) not in sys.path:
            sys.path.insert(0, str(src))

