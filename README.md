# Micrograph Deck Builder

**Turn a folder of microscopy channel TIFFs into a laid-out PowerPoint deck, without touching PowerPoint.**

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![GUI](https://img.shields.io/badge/GUI-PySide6-41cd52)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![Tests](https://img.shields.io/badge/tests-19%20passing-brightgreen)

![The layout step, showing a live preview of the exported slide](docs/img/3_sample_panel.png)

*Step 3 of the wizard. Left: layout presets as wireframe cards. Right: a live render of the
actual slide that will be exported — same code path as the exporter, so the preview cannot lie.*

[Who it's for](#who-its-for) · [Quick start](#quick-start) · [How it works](#how-it-works-step-by-step) ·
[What you get](#what-you-get) · [How it was tested](#how-it-was-tested) · [Example data](#example-data) ·
[Limits](#limits-and-non-goals) · [For developers](#for-developers)

---

## Who it's for

Bench scientists who image multi-channel fluorescence on a slide scanner and then need the
result as a figure deck — for a lab meeting, a progress review, or a figure draft.

The job it replaces is a genuinely miserable afternoon: 55 samples × 4 channels is 219 image
files, and building the deck by hand means dragging each one into PowerPoint, resizing it to
match its neighbours, aligning the grid by eye, labelling each tile with its channel, adding a
scale bar at the right length for the magnification, and keeping treatment groups in a
consistent order across every slide. Then a sample gets excluded and it all shifts by one.

This tool does that from a folder and a one-row-per-sample CSV, in about a minute, and will
redo it with a different layout as fast as you can click a different preset.

## What problem it solves

Three problems, in order of how much time they waste:

1. **Layout is combinatorial.** The same images want to be seen as channels × replicates for
   one treatment, then as treatments × replicates for one channel, then as a contact sheet.
   By hand each of those is a separate rebuild. Here they are one click apart, because the
   layout is computed from the data rather than drawn.
2. **Scale bars are quietly wrong.** A bar drawn once and copy-pasted across slides is wrong
   the moment an image has a different pixel size or gets scaled into a different cell. This
   computes bar length per image from µm/pixel and the cell's displayed width, and draws it as
   a native PowerPoint shape, so it stays correct and stays editable.
3. **Consistency across a deck.** Treatment order, channel order, labels, background and tile
   size are decided once and applied to every slide, instead of being re-established by hand
   on each one.

## Quick start

```bash
pip install -r requirements.txt
python tools/make_demo_data.py demo_data    # 219 example TIFFs + a treatments.csv
python -m slidebuilder
```

On Windows you can instead double-click `run_slidebuilder.bat`, which creates a local `.venv`
and installs into it on first run.

In the window: pick `demo_data/images` as the folder, `demo_data/treatments.csv` as the CSV,
click a layout preset, then Export.

> **How it handles file naming.** The app has to know which part of a filename is the channel
> before it can group anything. It tries the scheme that worked on your last folder, then the
> microscope's standard export convention — and uses either only if it actually fits at least
> half the folder. The demo data follows that convention, so it scans immediately.
>
> If neither fits, it asks instead of guessing: you highlight the channel (and optionally the ID
> and level) in an example filename and click the matching button. That is the point — any
> naming convention works, not just one hard-coded pattern — and whatever you tag is remembered
> for every later folder.

> **A note on the images in this README.** Group and channel names throughout are left
> deliberately unlabelled — *Group 1*, *Channel A* — because what a group or a channel contains
> is study information and has nothing to do with whether the tool works. The layouts, counts,
> warnings and scale bars are all real output.

## How it works, step by step

### 1. Point it at a folder

![Step 1, with the file-naming panel and the parsed sample table](docs/img/1_folder.png)

The app reads image sizes straight from the TIFF headers, so a folder of 219 files lists in
about a second without decoding any pixels.

Where the naming needs correcting, you highlight the parts of one example filename and tag them
**Channel**, **ID** or **Level**; the app builds the matching regular expression and reports how
many files it understood — here *"Matched 219 of 219 image files into 55 sample(s)"*. That
counter is the thing to watch: if it says 12 of 219, the scheme is wrong and nothing downstream
will be right.

Everything it inferred is then shown as a table, one row per sample, with a thumbnail, the
channels present as coloured chips, and the pixel dimensions. Note the two warnings it raised
without being asked: *2 distinct image sizes* and *Image_06 3.6: missing channel(s) 555*. A
missing channel is a warning rather than an error — that sample still exports, with a labelled
placeholder where the image would be.

### 2. Attach the treatment metadata

![Step 2, column mapping and the match report](docs/img/2_csv.png)

One CSV row per sample carries the treatment, the replicate, a label per channel
(`Channel A`, `Channel B`, `Channel C`) and an optional per-sample pixel size. The app guesses the column
mapping by name and lets you override every guess from a dropdown.

The **match report** is the important half of this screen. It states, before you continue, how
many samples matched, how many images have no CSV row, and how many CSV rows have no images —
so a typo'd sample ID surfaces here rather than as a silently missing tile forty slides later.
Treatment order is drag-sortable, because "control first" is a presentation decision the
software should not be making for you.

### 3. Choose a layout

Pick a preset card and the preview re-renders. The slide counter under the preview updates
live, which is the quickest sanity check there is — the same 55 samples give:

| Preset | What it produces | Slides |
|---|---|---|
| **Sample panel** | one slide per sample, its channels in a 2×2 | 55 |
| **Channels × replicates** | one slide per treatment, channels down, replicates across | 7 |
| **Treatments × replicates** | one slide per channel, treatments down, replicates across | 12 |
| **Contact sheet** | merge channel only, 3×4 per slide, grouped by treatment | 6 |

![Channels down, replicates across, one slide per treatment](docs/img/3_chan_by_rep.png)

![Treatments down, replicates across, one slide per channel](docs/img/3_treat_by_rep.png)

![Contact sheet of the merge channel, grouped by treatment](docs/img/3_contact_sheet.png)

Replicates are stacked **by position, not by name**: replicate 3 of the treated group lines up
under replicate 3 of the control whatever the two are actually called, and a group with fewer
replicates leaves a gap rather than shifting everything left. Row and column keys are taken
from all samples, not just the ones on the current slide, so every slide in the deck has the
same number of columns.

### 4. Export

![Step 4, after a finished export](docs/img/4_export.png)

Export runs on a worker thread with a progress bar and a working Cancel; the window stays
responsive. Images are embedded as JPEG at a chosen quality and maximum long edge, streamed one
at a time rather than all held in memory.

## What you get

A normal `.pptx` that opens in PowerPoint and is fully editable — not a picture of a deck:

- Every image is a real picture shape you can move, crop or replace.
- Scale bars are a native rectangle plus a text box, so you can restyle them.
- Titles, channel tags and row/column headers are real text boxes.
- Optional speaker notes list the source filename behind every tile, so any figure can be
  traced back to the file it came from.

**[`docs/demo_deck.pptx`](docs/demo_deck.pptx)** is a real 55-slide export produced by the
commands in [Quick start](#quick-start) — 2.1 MB, straight out of the app.

## How it was tested

Three layers, deliberately: the geometry is checked numerically, the pipeline is checked end to
end, and the documentation is generated rather than written.

**1. Unit tests on the pure-logic core.** `slidebuilder/core` imports nothing from the GUI, so
all of it is testable without a screen. 19 tests cover the parts most likely to be subtly
wrong rather than obviously broken:

```bash
python -m pytest -q tests        # 19 passed, 1 skipped
```

- **Filename parsing** across every awkward case the convention allows: no ID, no level, an ID
  but no level, hyphenated IDs, and files that should not match at all.
- **CSV matching**, including that `Image_01`, `01` and `1` all resolve to the same sample, and
  that duplicate rows are reported rather than silently last-one-wins.
- **Replicate numbering**, which is position-based and the easiest thing in the app to get
  quietly wrong.
- **Layout planning** for every preset: the number of slides, and that each cell holds the
  sample and channel it should.
- **Scale-bar length selection** — `nice_length(37) == 20`, `nice_length(0.7) == 0.5` — because
  a bar that reads "37 µm" is useless even when the arithmetic behind it is right.

**2. An opt-in test against a real acquisition.** `test_real_folder_smoke` runs the parser and
the layout planner over a genuine 55-sample folder and asserts it finds 55 samples and plans 55
slides. The images are not public, so the test skips unless `SLIDEBUILDER_REAL_FOLDER` points
at a folder — this is the one above that showed up as `1 skipped`. Synthetic data is good at
proving the maths; only real data proves the filenames in the wild are what you think.

**3. The screenshots are regenerated, not taken.** Every image on this page is produced by
`tools/make_screenshots.py`, which drives the real window through all four steps and calls
`QWidget.grab()`. Nothing here is a mock-up or a stale capture, and a UI change that breaks a
step breaks the screenshot build:

```bash
python tools/make_demo_data.py demo_data
python tools/make_screenshots.py                        # rewrites docs/img/*.png
SLIDEBUILDER_REAL_FOLDER=D:\scans python tools/make_screenshots.py   # ...from a real folder
```

The same script performs a real export at the end, so "it still exports" is checked on every
documentation rebuild.

**Known gap.** There is no automated check that the exported `.pptx` is structurally valid —
export success is asserted, but the file is then verified by opening it in PowerPoint by hand.
A test that reopens the deck with `python-pptx` and counts shapes per slide would close this.

## Example data

The repository ships a runnable example so the tool can be tried without any images of your own.

`tools/make_demo_data.py` writes **219 TIFFs** across **55 samples** — three channels plus a
pre-made merge, at a fixed random seed — with a matching `treatments.csv`. It reproduces the
shape of a real acquisition rather than a clean ideal case, because the awkward parts are what
break layout code:

- two distinct image sizes in one folder (736×424 and 800×460),
- one sample missing a channel,
- a set with no ID in the filename, which becomes `Image_00` and is labelled *(unnumbered)*,
- two levels (`.07`, `3.6`) per sample.

`examples/mockup_treatments.csv` is the CSV contract on its own: `source_id`, `treatment`,
`replicate`, one column per channel for its label, and `pixel_size_um`.

Group and channel names in both files are left unlabelled on purpose (`Group 1`, `Channel A`)
rather than naming compounds or markers. The file format is identical either way — put your own
names in the same columns and nothing else changes.

## Limits and non-goals

Stated plainly, because knowing what a tool refuses to do is part of trusting it:

- **It does not read `.vsi`.** Export your channels to TIFF first. (Its sibling project
  [`vsi-roi-batch-exporter`](https://github.com/dhlee47/vsi-roi-batch-exporter) does read `.vsi`.)
- **It does not edit images.** No contrast adjustment, no cropping, no recomputing a merge —
  the merge is used exactly as exported. What goes in is what lands on the slide.
- **It does not pick representative images for you.** That is a scientific judgement, and it
  was left out on purpose.
- **No quantification.** This builds figures; it does not measure anything.
- Windows-first. The core is pure Python and should run anywhere, but only Windows is tested.

## For developers

```
slidebuilder/core/   parsing, CSV matching, layout engine, geometry, thumbnails, PPTX export
                     — no GUI imports anywhere, fully unit-testable
slidebuilder/gui/    PySide6 four-step wizard
tools/               demo-data generator, screenshot driver, portable build script
tests/               core tests
```

The one architectural decision worth copying: `geometry.layout_slide()` returns a list of
placed rectangles and is called by **both** the exporter and the preview renderer. The preview
cannot drift from the output, because there is only one layout implementation and neither
caller is allowed its own.

```bash
python -m pytest -q tests                 # core tests
python tools/make_screenshots.py          # rebuild the README images
python tools/build_portable.py            # dist/SlideBuilder/ + a portable zip
```

`tools/build_portable.py` produces a PyInstaller one-folder build so the app can be handed to
someone with no Python at all, which is the actual distribution route for this kind of lab tool.

See [SPEC.md](SPEC.md) for the full specification: filename grammar, CSV contract, the layout
engine's dimension model, every preset's definition, and the binding core API the GUI codes
against.
