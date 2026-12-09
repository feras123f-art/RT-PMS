# PyInstaller build specification for the RT-PMS Windows desktop app.
from PyInstaller.utils.hooks import collect_all
from pathlib import Path

root = Path(SPECPATH).parent
datas = []
binaries = []
hiddenimports = []

for package in ["streamlit", "altair", "plotly", "pandas", "numpy", "pyarrow", "watchdog", "PIL"]:
    package_datas, package_binaries, package_hidden = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

for folder in ["analytics", "alerts", "config", "database", "simulation", "ui", "pages", ".streamlit"]:
    path = root / folder
    if path.exists():
        datas.append((str(path), folder))

datas.append((str(root / "app.py"), "."))

a = Analysis(
    ["desktop_launcher.py"],
    pathex=[str(root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "IPython", "notebook"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="RT-PMS",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)
