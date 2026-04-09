from pathlib import Path
import asyncio
import shutil
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parent
INPUT_FILE = ROOT / "example.bpmn"
OUTPUT_DIR = ROOT / "output"
OUTPUT_FILE = OUTPUT_DIR / "layouted_from_pythonmonkey.bpmn"
VENDOR_DIR = ROOT / "vendor"
BUNDLE_FILE = VENDOR_DIR / "bpmn-auto-layout.bundle.cjs"


def _find_npm_executable() -> str:
    candidates = []

    for name in ("npm.cmd", "npm"):
        found = shutil.which(name)
        if found:
            candidates.append(found)

    candidates.extend([
        r"C:\\nvm4w\\nodejs\\npm.cmd",
        r"C:\\Program Files\\nodejs\\npm.cmd",
        r"C:\\Program Files (x86)\\nodejs\\npm.cmd",
    ])

    seen = set()
    for candidate in candidates:
        if not candidate:
            continue
        candidate = str(Path(candidate))
        if candidate in seen:
            continue
        seen.add(candidate)
        if Path(candidate).exists():
            return candidate

    raise FileNotFoundError(
        "npm executable was not found. Ensure Node.js/npm is installed and available in PATH."
    )


def _run_npm_command(args: list[str]) -> None:
    npm_executable = _find_npm_executable()
    command = [npm_executable, *args]
    print(f"Using npm executable: {npm_executable}")
    print(f"Running npm command: {command}")
    subprocess.run(command, cwd=ROOT, check=True)


def _ensure_npm_dependencies() -> None:
    required_paths = [
        ROOT / "node_modules" / "bpmn-auto-layout",
        ROOT / "node_modules" / "esbuild",
    ]

    missing = [str(path) for path in required_paths if not path.exists()]
    if not missing:
        return

    print("Missing npm dependencies:")
    for path in missing:
        print(f"  - {path}")
    print("Running npm install ...")
    _run_npm_command(["install"])


def _ensure_bundle() -> None:
    if BUNDLE_FILE.exists():
        return

    print("Bundle not found, building it with npm...")
    _ensure_npm_dependencies()
    _run_npm_command(["run", "build:bundle"])

    if not BUNDLE_FILE.exists():
        raise FileNotFoundError(f"Bundle was not created: {BUNDLE_FILE}")


async def _run_layout(layout_process, xml: str):
    """Call layoutProcess while a Python asyncio loop is already running.

    PythonMonkey needs the loop to exist *before* calling async-capable JS
    functions / Promise bridges.
    """
    result = layout_process(xml)

    # PythonMonkey maps JS Promise -> Python awaitable.
    if hasattr(result, "__await__") or hasattr(result, "then"):
        result = await result

    return result


def _extract_layout_process(layout_mod):
    if hasattr(layout_mod, "layoutProcess"):
        return layout_mod.layoutProcess

    default_export = getattr(layout_mod, "default", None)
    if default_export is not None and hasattr(default_export, "layoutProcess"):
        return default_export.layoutProcess

    raise AttributeError("layoutProcess was not found on module or module.default")


def main() -> int:
    print("=== PythonMonkey + bundled bpmn-auto-layout MVP ===")
    print(f"Python executable: {sys.executable}")
    print(f"Input file: {INPUT_FILE}")

    if not INPUT_FILE.exists():
        print("ERROR: example.bpmn not found")
        return 1

    xml = INPUT_FILE.read_text(encoding="utf-8")
    print(f"Loaded BPMN XML, length = {len(xml)} chars")

    try:
        import pythonmonkey as pm
        print("Imported pythonmonkey successfully")
    except Exception:
        print("ERROR: failed to import pythonmonkey")
        traceback.print_exc()
        return 2

    try:
        _ensure_bundle()
        print(f"Requiring bundled module: {BUNDLE_FILE}")
        layout_mod = pm.require(str(BUNDLE_FILE))
        print(f"Module loaded: {layout_mod}")
    except Exception:
        print("ERROR: failed to require bundled bpmn-auto-layout")
        traceback.print_exc()
        return 3

    try:
        layout_process = _extract_layout_process(layout_mod)
        print(f"layoutProcess found: {layout_process}")
    except Exception:
        print("ERROR: module loaded, but layoutProcess was not found")
        traceback.print_exc()
        return 4

    try:
        print("Calling layoutProcess(...) inside asyncio.run(...) ...")
        result = asyncio.run(_run_layout(layout_process, xml))
        print(f"Result type after asyncio.run: {type(result)}")

        if not isinstance(result, str):
            result = str(result)

        OUTPUT_DIR.mkdir(exist_ok=True)
        OUTPUT_FILE.write_text(result, encoding="utf-8")
        print(f"SUCCESS: layouted BPMN saved to {OUTPUT_FILE}")
        return 0

    except Exception:
        print("ERROR: layoutProcess call failed")
        traceback.print_exc()
        return 6


if __name__ == "__main__":
    raise SystemExit(main())
