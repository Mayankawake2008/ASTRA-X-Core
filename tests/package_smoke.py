"""Verify a freshly built distribution without publishing anything."""

import subprocess
import sys
import tarfile
import venv
from pathlib import Path
from tempfile import TemporaryDirectory

WHEEL_CHECK = """
from importlib import import_module
from importlib.metadata import metadata, version
from pathlib import Path
import sys
import astra_x_core

assert Path(astra_x_core.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
assert version("astra-x-core") == astra_x_core.__version__
for name in (
    "astronomy", "constants", "data_quality", "datasets", "evidence",
    "references", "statistics", "uncertainty", "units", "validation",
):
    import_module("astra_x_core." + name)
from astra_x_core.astronomy import parallax_distance
from astra_x_core.validation import benchmark_summary
assert parallax_distance(0.1) == 10.0
assert benchmark_summary()["status"] == "PASS"
urls = metadata("astra-x-core").get_all("Project-URL") or []
assert any("github.com/Mayankawake2008/ASTRA-X-Core" in url for url in urls)
assert any("mayankawake2008.github.io/ASTRA-X-Core/" in url for url in urls)
print("Wheel installed in isolation: imports, metadata and benchmarks passed.")
"""


def main(dist_dir: Path) -> None:
    wheels = list(dist_dir.glob("*.whl"))
    sources = list(dist_dir.glob("*.tar.gz"))
    if len(wheels) != 1 or len(sources) != 1:
        raise RuntimeError("Expected exactly one wheel and one source distribution.")

    with tarfile.open(sources[0], "r:gz") as archive:
        names = {name.partition("/")[2] for name in archive.getnames() if "/" in name}
    required = {
        "mkdocs.yml",
        "requirements-docs.txt",
        "docs/index.md",
        "docs/scientific_references.json",
        "examples/reproducible_workflow.py",
        "LICENSE",
        "pyproject.toml",
    }
    if missing := required - names:
        raise RuntimeError(f"Missing source distribution files: {sorted(missing)}")
    forbidden = (
        "automation/backups/",
        "automation/reports/",
        "automation/logs/",
        "automation/state/",
        "automation/instructions/",
    )
    if any(name.startswith(forbidden) for name in names):
        raise RuntimeError("Source distribution contains private automation state.")
    print("Source distribution contents passed.")

    with TemporaryDirectory(prefix="astra-wheel-smoke-") as directory:
        root = Path(directory)
        env = root / "venv"
        venv.EnvBuilder(with_pip=True).create(env)
        executable = "Scripts/python.exe" if sys.platform == "win32" else "bin/python"
        python = env / executable
        subprocess.run(
            [
                str(python),
                "-I",
                "-m",
                "pip",
                "install",
                "--no-index",
                "--no-deps",
                str(wheels[0].resolve()),
            ],
            cwd=root,
            check=True,
        )
        subprocess.run([str(python), "-I", "-m", "pip", "check"], cwd=root, check=True)
        subprocess.run([str(python), "-I", "-c", WHEEL_CHECK], cwd=root, check=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tests/package_smoke.py DIST_DIRECTORY")
    main(Path(sys.argv[1]).resolve())
