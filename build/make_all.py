"""One command for everything: fetch pinned sources, build the data files, draw the maps, write the vault, the graph viewer,
the reader, the pgDoc index export, the place volume, the place drill and the inputs for a laid-out edition of Ruth (pgDoc itself is
optional: see build/make_edition.py).

    python build/make_all.py
"""
import pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
for step in ("fetch_sources.py", "build.py", "make_map.py", "make_vault.py", "make_graph.py", "make_reader.py",
             "make_index.py", "make_volume.py", "make_drill.py", "make_edition.py"):
    print(f"== {step}", flush=True)
    subprocess.run([sys.executable, str(HERE / step)], check=True)
