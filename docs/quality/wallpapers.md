# Wallpaper inspection

The five pairs match the ten approved JPEGs at Brand `28501bcabc56def06e733fe313d5d483b0a5308a`. Silk Dark is the pack default. All are opaque, baseline RGB, 2560 x 1440, below 32 MiB and free of orientation tags. GPL-3.0-only applies under CREDITS.md. No master, path, licence, default or pack fingerprint changed. No artistic replacement is pending. A future selection requires operator approval, before and after views and a new inspection. A Silk change also requires the identity generator and §11 banner checks.

## What reaches the desktop?

At Impossible OS `35688c5f15258083c4db3c31109294e7f51b884b`, Makefile lines 1176 to 1181 copy only `resources/backgrounds/background.jpg` to `$(SYSROOT)/Impossible/Web/Wallpaper/default.jpg` (desktop.c line 168). Its 402488 bytes have SHA-256 `6e8d5dc92c2c09c8a95f924449cfc0d8d9bba65c1d5b01718bfa555e52c2fc9d`. That matches the old OS silk-dark.jpg and differs from the pack's `af8261bf3658fd7cec01a1eb12abe57061b743cd83ad265cb5481cbd75b54c77`. The old OS silk-light.jpg has SHA-256 `d232b14b79174a7dc05e4faa37898d77410189d364b71bb8a648e3973beec69d` and has no install rule. Reproduce with `git -C "$(python3 tools/os_probe.py locate)" show 35688c5f:resources/backgrounds/background.jpg | sha256sum` and repeat for the two Silk files.

Every path in the sources map in wallpapers.json lacks a matching guest destination at that pin. Vesper, Tideglass, Faultline and Strata are absent in both modes. OS D08 T01 §12, §13 and §14 own mapping, import and adoption. The following results model the selected files using pinned desktop code. They do not establish guest delivery.

## Reproduction

Run `python3 tools/wallpaper_quality.py --check` with Pillow to verify the standalone selection, board, pack and inspected evidence. Add `--verify-os --previews previews/wallpapers-new` with a fresh output directory to reproduce all 70 PNGs. The replay needs NumPy, a C compiler, Brand history and the OS commit located by tools/os_probe.py. The original run took 21.60 seconds including PNG writes. Reusing one decode per master reduced replay without PNG writes from 13.18 to 9.31 seconds. On the clean repaired commit 044e14da8c3e8d239cbeb62893ed93852c2e729f the same replay took 8.35 seconds. All 70 RGB hashes and measurements matched on each run and all ten master files remained byte-identical. Compare each reopened PNG's RGB bytes with the first 20 hex digits of its SHA-256 below. The sidecar holds SHA-256 values for the ten original files, the reviewed notes and each exact measured row bound to the notes digest. The observations map records my per-view source decisions for sharpness, alignment, weight, spacing, clipping, crop, banding, compression, intrinsic seam and mode assignment. The S and T transform effects are separate from source defects. Record a source defect as defect and its disposition as pending. The check refuses pending decisions until selection and reinspection. Reinspect the affected views before renewing these records.

The host builds the OS stb JPEG decoder without SIMD and image_scale.c unchanged against host memory surfaces. It reproduces the 14 px Selawik ASCII atlas advances, baseline, kerning and coverage from gfx_text.c and the one-pixel black shadow and white text from desktop.c lines 349 to 436. Only the labels are overlaid. Their centres sit 44 px from the right edge and origins at y = 72, 156 and 240. The reference check compares the mask and selected pixels independently of the report. All foreground crops were reviewed at 1:1. The comparison against full-frame thumbnails caught localized failures such as the Control Panel highlight on Tideglass Dark HD that a whole-image brightness test misses.

## Inspection decisions

These observations apply to both modes of each named pair in every row below. I checked full compositions, native detail crops and label strips, then reopened all full-resolution PNGs for byte checks. The checks cannot exclude subtle display-dependent banding. No visible source seam, anomalous edge truncation, ringing, eight-pixel grid, stepped gradient or unintentional blur appeared in the inspected detail. The labels retain weight and spacing across all views. Light modes consistently have higher mean luma than their dark partners.

- Silk keeps the crossing folds below the open field. The light blue field and dark navy falloff stay smooth. Center enlarges the crossing against the lower edge. Fill keeps both ribbons. Silk Dark alone clears every foreground check in every mode.
- Vesper keeps the pink and violet plume on the right, with soft outer wisps and a distinct narrow inner curl. Fill brings the dark plume under the text. Center cuts the tip and leaves the lower curl at the right edge.
- Tideglass keeps a thin gold edge above the reflection. The lifted crest moves under the labels in Fill. Center reveals only the inclined face. The bright cyan line competes with the dark variant's text even at HD.
- Faultline keeps its diagonal copper fissure and heavier grain in both stone fields. Center places the fissure low on the right. The brightest fragments interrupt white glyphs on both variants. The high detail score follows irregular grain rather than a repeating block pattern.
- Strata keeps separated green layers with continuous fine rims. Center crops the upper crest. Fill pushes the rims through the label column. The gold line in the dark native view crosses Control Panel.

Native retains the whole master. HD uses 1920 x 1080 bilinear stretch. At 1024 x 768, Fill removes 320 px on each side before bilinear scaling, Stretch compresses the horizontal proportion to 75%, Fit places 96 black rows above and below the 1024 x 576 picture, and Center starts at source (768, 336). Stretch and Fit use the OS box filter. Fit puts Computer on black. Tile at 2880 x 1620 repeats the left and top edges at x = 2560 and y = 1440. Each pair shows a discontinuity there. These are full-bleed compositions with no seamless repeat requirement. The expected letterbox edges, repeated joins and squeeze come from the selected mode. No source repair is justified.

Y is mean eight-bit luma. D is mean absolute horizontal and vertical neighbour difference, B the same at eight-pixel boundaries, F the percentage of identical neighbours and E the highest mean jump across a row or column. Measurements precede text. These are inspection cues, not automatic judgments of artistic quality. The three ratios are worst white-to-shadowed-background relative luminance contrasts under glyph coverage of at least half for Computer, Recycle Bin and Control Panel respectively.

C identifies a value below the local 4.5:1 screening threshold. This occurred in all 35 light views and 13 dark views. The offset shadow does not protect every stroke. The OS should evaluate a contrast-aware label backing against these views. S and T record expected stretch distortion and tile joins. OS indicates consumer-owned behavior, with only C requiring follow-up. Pass means none of these three conditions occurred. The master observations above apply independently of each foreground result.

## View measurements

| Master/view | RGB hash | Y | D | B | F | E | Label ratios | Flags | Owner |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| silk-light/native | 4554d3cec41c149401de | 209.7 | 0.66 | 0.87 | 59.7 | 3.46 | 1.50/1.45/1.43 | C | OS |
| silk-light/hd | 2907709a73607e27768a | 209.7 | 0.77 | 0.79 | 54.7 | 3.89 | 1.48/1.42/1.40 | C | OS |
| silk-light/fill | deaf35c7bbfb90dbafb8 | 210.7 | 0.96 | 1.03 | 49.4 | 5.58 | 1.42/1.33/1.32 | C | OS |
| silk-light/stretch | 70e77e9b46581ba5ee65 | 209.3 | 0.92 | 0.88 | 49.1 | 4.85 | 1.45/1.39/1.38 | C+S | OS |
| silk-light/fit | 1eb073ce458e319e7096 | 157.0 | 0.99 | 2.93 | 61.4 | 212.08 | 21.00/1.43/1.36 | C | OS |
| silk-light/center | 4f299fc8345efc0324f9 | 213.1 | 0.74 | 0.95 | 57.9 | 3.73 | 1.30/1.30/1.30 | C | OS |
| silk-light/tile | c9e71332b6ad8b741de6 | 210.3 | 0.62 | 0.89 | 61.0 | 19.72 | 1.39/1.35/1.33 | C+T | OS |
| silk-dark/native | 4d0e2dbe506df735ac59 | 27.9 | 0.80 | 1.00 | 62.2 | 5.12 | 19.83/19.62/19.45 | ok | pass |
| silk-dark/hd | d9aa97154f41d45983fd | 27.9 | 0.92 | 0.94 | 57.8 | 6.25 | 19.78/19.45/19.11 | ok | pass |
| silk-dark/fill | 21e8ac060fa0cbe0a94b | 31.0 | 1.25 | 1.35 | 51.9 | 8.41 | 19.09/18.29/17.47 | ok | pass |
| silk-dark/stretch | 13483938c127e4f89738 | 27.6 | 1.09 | 1.04 | 55.1 | 6.73 | 19.50/18.76/18.59 | S | OS |
| silk-dark/fit | fa3c5dbf31ad7384d31f | 20.7 | 0.86 | 0.98 | 66.6 | 11.02 | 21.00/19.53/18.51 | ok | pass |
| silk-dark/center | bb10a89010bd3562bc3d | 44.7 | 1.17 | 1.39 | 56.4 | 4.70 | 17.47/16.74/15.90 | ok | pass |
| silk-dark/tile | 36115e1f20a0be8b1511 | 24.8 | 0.71 | 0.92 | 64.4 | 8.29 | 19.79/19.62/19.62 | T | OS |
| vesper-light/native | 86132c96b6d80c50deed | 214.1 | 1.09 | 1.28 | 44.0 | 2.65 | 1.19/1.46/1.11 | C | OS |
| vesper-light/hd | 6864ad3d84a2aa136a4a | 214.1 | 1.31 | 1.31 | 39.0 | 3.23 | 1.20/1.18/1.09 | C | OS |
| vesper-light/fill | 9251583c2eae075c0323 | 212.8 | 1.82 | 1.91 | 31.4 | 4.79 | 1.30/1.02/1.28 | C | OS |
| vesper-light/stretch | d80b7ebde548fef850d7 | 213.7 | 1.71 | 1.60 | 34.9 | 4.51 | 1.41/1.16/1.46 | C+S | OS |
| vesper-light/fit | 67e5bc2fceedafa4f607 | 160.3 | 1.62 | 3.44 | 50.9 | 213.32 | 21.00/1.14/1.24 | C | OS |
| vesper-light/center | a96d9331d4b94374779f | 223.0 | 0.96 | 1.15 | 47.6 | 2.20 | 1.55/1.44/1.33 | C | OS |
| vesper-light/tile | 31bbd51124435bec15e2 | 215.9 | 1.05 | 1.33 | 45.9 | 31.33 | 1.21/1.26/1.24 | C+T | OS |
| vesper-dark/native | 0a7b6d947c6948c1885e | 42.9 | 0.90 | 1.09 | 50.4 | 2.58 | 15.76/16.38/13.24 | ok | pass |
| vesper-dark/hd | bfb67faf3dc04408130a | 42.9 | 1.09 | 1.09 | 44.9 | 3.00 | 15.80/11.88/9.55 | ok | pass |
| vesper-dark/fill | 253482254071bcfb217c | 47.2 | 1.49 | 1.57 | 37.2 | 4.91 | 3.16/1.98/2.91 | C | OS |
| vesper-dark/stretch | be302d81507a050503ed | 42.5 | 1.41 | 1.34 | 41.0 | 3.91 | 13.72/9.77/14.33 | S | OS |
| vesper-dark/fit | 04a34c5aab4c38a612f2 | 31.9 | 1.18 | 1.51 | 55.3 | 39.36 | 21.00/6.54/8.74 | ok | pass |
| vesper-dark/center | 374b1ba696d872ee4538 | 43.3 | 0.90 | 1.09 | 50.8 | 2.94 | 9.67/8.79/6.48 | ok | pass |
| vesper-dark/tile | 92d766ade4b2f8c67833 | 39.5 | 0.88 | 1.13 | 52.5 | 21.38 | 19.44/19.44/19.50 | T | OS |
| tideglass-light/native | 5e00787bc4145cd7a13f | 219.2 | 1.02 | 1.20 | 57.9 | 8.93 | 1.53/1.48/1.38 | C | OS |
| tideglass-light/hd | 275614f8a58dd03379be | 219.2 | 1.23 | 1.24 | 51.9 | 9.99 | 1.52/1.38/1.19 | C | OS |
| tideglass-light/fill | 55dbe7ed3e60f5ae3c4c | 220.0 | 1.65 | 1.74 | 45.2 | 12.83 | 1.40/1.20/1.06 | C | OS |
| tideglass-light/stretch | cb1ec3b8fb1bb72fcb0e | 218.9 | 1.59 | 1.48 | 47.3 | 13.13 | 1.46/1.19/1.44 | C+S | OS |
| tideglass-light/fit | a252845a28cd0c6827ae | 164.1 | 1.55 | 3.50 | 60.3 | 214.46 | 21.00/1.43/1.56 | C | OS |
| tideglass-light/center | 6e39845f7465ce2e6148 | 222.5 | 1.82 | 1.99 | 50.4 | 4.80 | 1.24/1.65/1.32 | C | OS |
| tideglass-light/tile | fbead2b5e330e7efbc99 | 219.5 | 0.91 | 1.14 | 59.6 | 24.02 | 1.37/1.32/1.30 | C+T | OS |
| tideglass-dark/native | 6e10cdf48cfd0a1ccec2 | 41.2 | 1.40 | 1.56 | 58.2 | 12.25 | 18.82/18.27/17.22 | ok | pass |
| tideglass-dark/hd | 5e005210f8879aff9848 | 41.2 | 1.72 | 1.72 | 52.6 | 15.26 | 18.71/17.57/1.92 | C | OS |
| tideglass-dark/fill | 88cfc8e704fe0053b048 | 44.3 | 2.43 | 2.55 | 45.5 | 20.08 | 15.41/4.84/1.65 | C | OS |
| tideglass-dark/stretch | 3a51572b1f94b7c93129 | 40.9 | 2.30 | 2.10 | 49.4 | 20.31 | 17.81/2.17/11.08 | C+S | OS |
| tideglass-dark/fit | 169fa297da90999f5c66 | 30.6 | 1.94 | 2.07 | 62.0 | 24.01 | 21.00/17.71/10.18 | ok | pass |
| tideglass-dark/center | 0797bc64b3bacf10a28a | 60.4 | 2.93 | 3.10 | 47.5 | 10.91 | 1.75/11.48/3.40 | C | OS |
| tideglass-dark/tile | 1a6410deb6568b1200ad | 36.0 | 1.21 | 1.40 | 60.7 | 21.56 | 19.16/19.16/19.16 | T | OS |
| faultline-light/native | 1c6995ffc9bcbea50047 | 190.8 | 4.39 | 4.58 | 9.5 | 6.88 | 1.14/1.26/1.65 | C | OS |
| faultline-light/hd | 180ed583cea4d69621db | 190.8 | 5.06 | 5.10 | 8.5 | 7.89 | 1.08/1.55/1.15 | C | OS |
| faultline-light/fill | 4bc7f5170ada5958d052 | 191.5 | 6.58 | 6.89 | 6.6 | 10.96 | 1.37/1.14/1.07 | C | OS |
| faultline-light/stretch | 4514249a5fa98e47c18d | 190.4 | 6.53 | 6.14 | 6.9 | 10.57 | 1.16/1.41/1.08 | C+S | OS |
| faultline-light/fit | e34b6c72f8193edeeb8b | 142.8 | 5.29 | 7.02 | 30.1 | 191.61 | 21.00/1.12/1.20 | C | OS |
| faultline-light/center | 9d1b7b9219868027ec0a | 192.5 | 4.15 | 4.34 | 9.8 | 7.48 | 1.32/1.34/2.19 | C | OS |
| faultline-light/tile | 62610179ce91a4a5daa7 | 191.0 | 4.22 | 4.46 | 9.8 | 21.86 | 1.65/1.54/1.54 | C+T | OS |
| faultline-dark/native | 49bc94e642450a49c4a8 | 40.4 | 3.33 | 3.53 | 15.4 | 7.07 | 3.65/9.99/11.52 | C | OS |
| faultline-dark/hd | e087fcda5bf440c8557a | 40.4 | 3.75 | 3.77 | 14.0 | 7.81 | 1.57/10.07/5.93 | C | OS |
| faultline-dark/fill | 7445aa65bbb41ed664e7 | 41.3 | 4.77 | 5.08 | 10.7 | 8.74 | 6.73/3.89/1.15 | C | OS |
| faultline-dark/stretch | 598f5f71f66d89b3c35d | 40.0 | 4.62 | 4.39 | 12.4 | 10.15 | 1.87/7.50/6.15 | C+S | OS |
| faultline-dark/fit | d75c51e24dfe5f99e3f3 | 30.0 | 3.54 | 3.88 | 34.4 | 42.43 | 21.00/1.52/6.44 | C | OS |
| faultline-dark/center | db83f062d31436d39ac3 | 41.4 | 3.27 | 3.46 | 13.0 | 6.14 | 9.61/5.98/12.14 | ok | pass |
| faultline-dark/tile | f5aeee4f0606d50200d6 | 38.5 | 3.11 | 3.35 | 16.9 | 23.25 | 17.56/16.57/17.05 | T | OS |
| strata-light/native | e75a897e2ea0f8fed860 | 217.9 | 1.09 | 1.30 | 43.8 | 3.94 | 1.16/1.17/1.08 | C | OS |
| strata-light/hd | cab6f1dcadfe6c7e7a34 | 217.9 | 1.25 | 1.25 | 39.7 | 4.62 | 1.17/1.00/1.54 | C | OS |
| strata-light/fill | b95b9d3066a573142051 | 217.5 | 1.59 | 1.70 | 34.5 | 4.42 | 1.22/1.06/1.06 | C | OS |
| strata-light/stretch | 3ff2094dc74f8aa075d5 | 217.6 | 1.49 | 1.42 | 37.5 | 5.63 | 1.17/1.71/2.03 | C+S | OS |
| strata-light/fit | 0bd05847285cdfa8b86c | 163.1 | 1.43 | 3.48 | 53.6 | 237.84 | 21.00/1.18/1.36 | C | OS |
| strata-light/center | ddf2e01b5992387d8333 | 219.5 | 1.14 | 1.34 | 46.4 | 3.49 | 1.59/1.45/1.34 | C | OS |
| strata-light/tile | 04ceed6edd1cafb65904 | 222.3 | 0.98 | 1.31 | 47.7 | 38.46 | 1.06/1.06/1.06 | C+T | OS |
| strata-dark/native | fb355c7257fa21efea86 | 32.0 | 1.53 | 1.75 | 42.3 | 7.90 | 7.75/9.85/1.34 | C | OS |
| strata-dark/hd | da84c62576502606a3f3 | 32.0 | 1.75 | 1.77 | 38.2 | 9.28 | 8.51/1.16/8.99 | C | OS |
| strata-dark/fill | ea201ff7d829352aa7ff | 32.6 | 2.32 | 2.49 | 32.4 | 6.79 | 2.37/1.18/1.25 | C | OS |
| strata-dark/stretch | c8b41727f7f8305e8c17 | 31.6 | 2.12 | 2.03 | 36.5 | 9.68 | 9.04/9.81/15.72 | S | OS |
| strata-dark/fit | 99ce47468d387f672cea | 23.7 | 1.65 | 1.86 | 52.7 | 28.77 | 21.00/9.16/6.41 | ok | pass |
| strata-dark/center | ff8ee7ef6da212d700a5 | 38.6 | 2.12 | 2.33 | 39.4 | 6.12 | 8.57/7.47/6.06 | ok | pass |
| strata-dark/tile | 11c7795cae419d428b43 | 29.8 | 1.35 | 1.63 | 46.0 | 28.54 | 19.13/19.08/19.13 | T | OS |
