"""Regenerate every screenshot in the README, from synthetic demo data only.

Run this after any visible UI change so the README never drifts from the app:

    python tools/make_demo_data.py demo_data
    python tools/make_screenshots.py

It drives the real window through all four wizard steps and saves a PNG per step into
docs/img/. Nothing here is a mock-up: each image is a genuine `QWidget.grab()` of the
running app, laid out by the same code that ships.

The images are 219 generated TIFFs of coloured blobs (`tools/make_demo_data.py`), so no
real acquisition is ever needed -- or committed -- to rebuild the documentation.

Set SLIDEBUILDER_SHOW=1 to watch it happen in a visible window; by default it renders
offscreen so it can run on a build machine with no display.
"""

import os
import sys
import time

# Render without a display unless the caller asked to watch.
if not os.environ.get("SLIDEBUILDER_SHOW"):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

sys.path.insert(0, os.getcwd())

from PySide6.QtCore import Qt  # noqa: E402

from slidebuilder.core.parse import DEFAULT_PATTERN  # noqa: E402
from slidebuilder.gui.app import make_app  # noqa: E402

app = make_app()

from slidebuilder.gui.main_window import MainWindow  # noqa: E402

IMAGES = os.path.abspath(os.path.join("demo_data", "images"))
CSV = os.path.abspath(os.path.join("demo_data", "treatments.csv"))
OUT = os.path.abspath(os.path.join("docs", "img"))

if not os.path.isdir(IMAGES):
    sys.exit("No demo data. Run:  python tools/make_demo_data.py demo_data")
os.makedirs(OUT, exist_ok=True)


def pump(ms=800):
    """Let Qt deliver queued signals for a while. The wizard does its scanning, thumbnailing
    and exporting on worker threads, so the main thread has to keep servicing events for any
    of it to finish -- there is no running event loop in a script like this one."""
    deadline = time.time() + ms / 1000
    while time.time() < deadline:
        app.processEvents()


def wait(condition, timeout=240):
    deadline = time.time() + timeout
    while not condition() and time.time() < deadline:
        app.processEvents()
    if not condition():
        raise TimeoutError("the window never reached the expected state")


def shot(name):
    pump(500)
    path = os.path.join(OUT, name + ".png")
    window.grab().save(path)
    print("wrote", os.path.relpath(path), flush=True)


window = MainWindow()
window.resize(1280, 800)
window.show()
state = window.state

# --- Step 1: folder -----------------------------------------------------------------
# The naming panel normally asks the user to tag an example file name the first time they
# ever open a folder. These demo files follow the built-in convention, so we hand the app
# its own DEFAULT_PATTERN and go straight to scanning.
folder_step = window.steps[0]
folder_step.pattern.setText(DEFAULT_PATTERN)
folder_step.start_scan(IMAGES)
wait(lambda: state.scan is not None)
pump(4000)  # let the thumbnail worker fill the table before we photograph it
shot("1_folder")

# --- Step 2: treatment CSV ----------------------------------------------------------
window.go(1)
window.steps[1].load(CSV)
pump(1500)
shot("2_csv")

# --- Step 3: layout presets ---------------------------------------------------------
window.go(2)
layout_step = window.steps[2]
layout_step.pixel.setText("0.65")  # turns the scale bar on
pump(1200)
for preset in ("sample_panel", "chan_by_rep", "treat_by_rep", "contact_sheet"):
    layout_step.pick_preset(preset)
    pump(2500)
    print(f"  {preset}: {layout_step.pos.text()}", flush=True)
    shot("3_" + preset)

# --- Step 4: export -----------------------------------------------------------------
window.go(3)
export_step = window.steps[3]
out_pptx = os.path.abspath(os.path.join("demo_data", "demo_deck.pptx"))
export_step.out.setText(out_pptx)
export_step.start(confirm=False)
wait(lambda: export_step.worker is None)
pump(800)
shot("4_export")
print(export_step.status.text(), flush=True)

window.close()
print("done")
