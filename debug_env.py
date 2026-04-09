from __future__ import annotations

from pathlib import Path
import os
import shutil
import sys

print("=== PythonMonkey BPMN MVP / Environment Check ===")
print(f"Python executable: {sys.executable}")
print(f"Python version   : {sys.version}")

root = Path(__file__).resolve().parent
print(f"Project root     : {root}")
print(f"node_modules dir : {(root / 'node_modules').exists()}")
print(f"example.bpmn     : {(root / 'example.bpmn').exists()}")
print(f"bundle exists    : {(root / 'vendor' / 'bpmn-auto-layout.bundle.cjs').exists()}")
print(f"npm.cmd          : {shutil.which('npm.cmd')}")
print(f"npm              : {shutil.which('npm')}")
print(f"APPDATA          : {os.environ.get('APPDATA')}")
print(f"COMSPEC          : {os.environ.get('COMSPEC')}")

try:
    import pythonmonkey as pm
    print("pythonmonkey     : OK")
    print(f"pythonmonkey mod : {pm.__file__}")
except Exception as e:
    print("pythonmonkey     : FAILED")
    print(repr(e))
    raise
