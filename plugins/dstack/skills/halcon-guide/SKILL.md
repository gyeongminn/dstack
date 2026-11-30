---
name: halcon-guide
description: "HALCON concepts and methods from the HALCON manuals installed on this machine: choosing a matching, measuring, classification, or data-code approach; calibration and 3D vision; image acquisition; parallel programming and memory; the C++, .NET, Python, and C interfaces (HObject, HTuple, HDevEngine). Use when a HALCON question or HALCON code needs more than one operator's reference page. A single operator's signature or parameters go to halcon-operator."
---

# HALCON guide

Answer HALCON concept and method questions from the manuals on this machine. dstack ships no manual text. A script turns the user's own `$HALCONROOT/doc/pdf` manuals into a local text cache outside every repo, and this skill reads only the sections a question needs.

The cache is MVTec's copyrighted text. Never copy it into a repo, a commit, or a shared document. Quote short passages in a reply only, and cite the manual and page.

## Operator questions

One operator's signature, parameters, allowed values, or examples → the **halcon-operator** skill. Come back here for the method around it: which approach fits, how the steps chain, what the manual advises.

## Build the cache (once per HALCON version)

`${CLAUDE_SKILL_DIR}` is this skill's folder. If you read this file directly, use the folder that holds it.

```
python "${CLAUDE_SKILL_DIR}/scripts/build_index.py"
```

- Needs Python 3.10+ and one package, `pypdf` (`python -m pip install pypdf`).
- Reads `$HALCONROOT/doc/pdf` (`--root <dir>` overrides) and detects the version from the install (`version.txt`, else the folder name).
- Writes `%LOCALAPPDATA%/dstack/halcon/<version>/` on Windows, `$XDG_CACHE_HOME` or `~/.cache` elsewhere (`--out <dir>` overrides). It writes nothing outside that folder.
- Prints the cache folder on its last line. A second run returns at once and prints the same folder, so run it to find the cache too. `--force` rebuilds.
- Measured on a 24.11 install: 20 manuals, 4,431 headings, 14 MiB, about 75 s.

The cache holds one `<manual>.md` per PDF, with `[page N]` markers (PDF page numbers) and the PDF outline as Markdown headings, plus `INDEX.md`. `INDEX.md` lists every heading as `<file>:<line> <## heading> (p. N)`.

## Lookup protocol

Never load a whole manual. The operator reference alone runs to 177,000 lines.

1. Pick the manual from the topic map below. When unsure, read the `## Manuals` table at the top of `INDEX.md`.
2. Grep `INDEX.md` for the topic within that manual, for example `^solution_guide_ii_b_matching\.md:.*Shape`. `INDEX.md` has over 4,000 lines, so grep it rather than reading it whole.
3. Read the manual from about the hit's line (offset = line - 2, limit 100 to 200). Read only that section.
4. Not enough → move the offset forward, or look up the section a "see section X" pointer names in `INDEX.md`.
5. A sweep across many manuals → an `Agent` with `subagent_type: "Explore"` and `model: "haiku"` that greps the cache and returns `file:line` hits with short excerpts. Its brief says "do not edit files".

Answer with the manual and PDF page of each section you used.

## Topic map

File names match the cache. Which manuals exist depends on the version and the install options; the `## Manuals` table lists this install's.

| file | topics |
|---|---|
| `solution_guide_i.md` | Overview of machine vision methods and how to choose one: image acquisition, regions of interest, blob analysis, 1D measuring, pixel and subpixel edge extraction, structured light, contour processing, 2D and 3D matching, variation model, classification, color, texture, bar codes, data codes, OCR and Deep OCR, stereo, visualization, compute devices (GPU), I/O devices |
| `solution_guide_ii_a_image_acquisition.md` | Acquisition interfaces, connecting to a camera or frame grabber, configuring the device, real-time grabbing, external triggers, multiple cameras, image and parameter details |
| `solution_guide_ii_b_matching.md` | Matching in depth: preparing the template, reusing models, image pyramids, speeding up the search, using results; correlation-based (NCC), shape-based, local deformable, perspective deformable, and descriptor-based matching |
| `solution_guide_ii_c_2d_data_codes.md` | 2D data codes (Data Matrix ECC 200, QR, Micro QR, PDF417, Aztec, DotCode): first example, model adaptation, preprocessing difficult images, problem handling, print quality checks |
| `solution_guide_ii_d_classification.md` | Classification theory and choices (MLP, SVM, GMM, k-NN, deep learning), classifying general features, image segmentation by classification, OCR classifiers, practical tips |
| `solution_guide_iii_a_1d_measuring.md` | 1D measuring with measure objects: edges and edge pairs along a line or arc, fuzzy measuring |
| `solution_guide_iii_b_2d_measuring.md` | 2D measuring: basic tools, choosing a tool, worked examples (distances, angles, areas, shapes) |
| `solution_guide_iii_c_3d_vision.md` | Camera calibration, metric measurement in a plane with one camera, 3D pose of known objects, stereo, sheet-of-light laser triangulation, depth from focus, robot vision (hand-eye), calibrated and uncalibrated mosaicking, rectifying distortions |
| `surface_based_matching.md` | Surface-based 3D matching: workflow, data requirements, troubleshooting, speed and robustness tips, background removal |
| `programmers_guide.md` | Choosing an interface; HALCON/C++, HALCON/.NET, HALCON/Python, HALCON/C (parameter classes such as HObject and HTuple, building applications, return values); HDevEngine from C++, .NET, and Python; parallel programming with HALCON; tips and tricks |
| `parallel_programming.md` | Automatic operator parallelization, task parallelization, pipelining, producer-consumer patterns |
| `memory_management.md` | HALCON caches, image data memory, suspected memory leaks, memory FAQ |
| `gray_value_interpolation.md` | Gray value interpolation for image transformations and measure objects (nearest neighbor, bilinear with or without smoothing, bicubic) with examples |
| `hdevelop_users_guide.md` | HDevelop: programming, procedures, the GUI, assistants, the HDevelop language, remote debugging, code export to C++, C#, and other languages |
| `extension_package_programmers_manual.md` | Writing your own operators as extension packages, HALCON data types, error codes |
| `quick_guide.md` | HALCON architecture and how to start developing applications |
| `installation_guide.md` | Installation, licenses, Docker containers, troubleshooting |
| `technical_updates.md` | Behavior changes that affect existing code (handles, UTF-8 encoding) |
| `arm_based_platforms.md` | Running and building HALCON applications on Arm platforms |
| `reference_hdevelop.md` | The operator reference by chapter (matching, measuring, calibration, deep learning, and more). Use the chapter introductions for concepts; for one operator, use **halcon-operator** |

## When to reach for this skill while coding

1. Choosing an approach, such as which matching method suits a part, or 1D versus 2D measuring.
2. A HALCON error or exception whose cause needs the manual's explanation.
3. Tuning model parameters, such as `create_shape_model` contrast or pyramid levels, where the solution guide explains the trade-offs. Take exact allowed values from **halcon-operator**.
4. Interface code (HObject lifetime, HTuple conversion, HDevEngine calls) in C++, C#, or Python.
