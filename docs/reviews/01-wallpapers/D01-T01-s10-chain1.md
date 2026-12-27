# D01 T01 §10: A page for each design

## Plan self-check:

1. The first page is long because each card carries everything of its design. The page of a design takes that over, and the first page keeps what it is good at: to try and to choose.
2. `design/SPEC.md` has the page: what stands where at 1280 and at 390 pixels, on light and on dark ground, with and without scripts, and what the arrow keys do.
3. The script of the page is `site/design.js`; what both pages share (the line, the icons, the full screen) is `site/desk.js`. The plan said `site/walls.js` for the choice of the file and is corrected.
4. The file that fits is chosen by the pixels of the screen: it covers the screen, has the nearest shape, and is the smallest of those. A phone gets the tall picture, or, where a design has none, the one for tablets, which keeps the best part, as the first page says.
5. The address is `/<design>/`. A design with the name of a folder of the website is refused, so nothing is written over. The old addresses after `#` never reach a server, so a script leads them on.
6. The clock: `tools/views.py` measures white and near black behind the box of the clock on three phones, and the page takes the better one for each light. The browser check measures both again in the picture that is shown.
7. GNOME: Files offers "Run as a Program" for a script that may be executed. The ZIP needs that mark, which the kit of Impossible Icons gives since 6ac171c. Tried on GNOME 46 and GNOME 50 with a real right click.
8. Every pack of 1.2.3 stays as it is but the one for GNOME, so this goes out as 1.3.0.
9. To reverse it: take `site/design.html`, `site/design.js` and `page()` of `tools/website.py` away and give the cards of the first page their rows back. Shared addresses `/<design>/` would then be dead, which is the cost.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T03:25:11Z
- Candidate: 566e5179fb7a45aea07607ddb13266338de80cd6
- Effort: medium
- Lenses: plan
- Lines: 30
- Digest: 25ecf07406b752d7

1. **P1.** The threat model omits the users who run the feature. Lines 358, 373–374. **Path:** Visitors open pages on desktop and mobile browsers, and GNOME users run downloaded programs against their existing settings. **Evidence:** traced `design/SPEC.md:17-18`, `todo/01-wallpapers/TODO-01-wallpapers.md:331-335`. Extend the model to browser navigation, external URL fragments, unavailable downloads, GNOME 46 through the newest supported version, interrupted installation, full disks and preservation of user settings. Retain the existing Windows and macOS release guarantees.

2. **P1.** Screen matching has no definition of the correct result. Line 368. **Path:** A visitor uses a 4K display with Silk, a high-density laptop, a tablet or a phone without a dedicated portrait original. **Evidence:** traced `manifest.json:15-45,55-77,864-877`, `tools/website.py:51-56`. Define selection by physical resolution, aspect ratio, pixel density, available originals and chosen light. Specify fallback without enlargement, distinguish the tablet crop from a genuine portrait original, and test both lights, orientation changes, scaled displays and unavailable screen information. Assert the downloaded bytes against the expected manifest entry.

3. **P1.** Design navigation conflicts with the comparison slider. Line 369. **Path:** A keyboard user focuses the divider and presses Left or Right to compare the pictures. **Evidence:** traced `design/SPEC.md:8-10`, `tools/browser/product.mjs:35`, `tools/website.py:49-50`. Scope navigation shortcuts so the slider, radio controls, dialogs and other interactive elements retain their native keys. Provide named, touch-accessible previous and next controls. Test both directions, wrapping, focus, Back and Forward, including no navigation while adjusting the divider.

4. **P1.** The GNOME launchers cannot ship through the existing archive contract unchanged. Lines 364, 373–374. **Path:** Release generation packages the launchers, the release validator opens the ZIP, and a user extracts it with Files. **Evidence:** traced `tools/packs.py:87-109`, `tools/common/shell.py:67-76`, `tests/open_release.py:33`, `tests/test_packs.py:91`, `tests/gnome.Dockerfile:4-5`. Add both executable entries to the archive with the correct permissions, update the exact-member checks and bundled instructions, install Files in the test environment, and prove extraction and execution through Files using the actual release ZIP without manual permission repairs.

5. **P1.** The graphical GNOME path lacks refusal and recovery behaviour. Line 373. **Path:** A user launches installation or removal from Files with an incomplete extraction, insufficient disk space, unavailable settings service or a background changed since installation. **Evidence:** traced `install/gnome.sh:26,122,182`, `tests/gnome.sh:92-122,163-180,230-277`. Require visible success and actionable failure messages without a terminal, preserve the existing installer’s recovery and ownership guarantees, and test switching designs, repeated removal, later user changes, interrupted runs and retry through the launchers. Verify the actual desktop and stored settings after each transition.

6. **P1.** Publication precedes the commit that must supply its files. Lines 360–364, 374–375. **Path:** The maintainer follows the written order and tags the existing commit, or adds the changelog without updating the release version. **Evidence:** traced `family.json:4`, `tools/release.py:78-87`, `.github/workflows/release.yml:3-8,32`. Prepare `family.json`, changelog, launchers, pages and tests before committing and tagging the exact tested candidate. Require the resulting `release.json` and deployed pages to identify 1.3.0. Compare each live response with the corresponding tested artifact by design, system and digest. A complete download of another valid pack must fail.

7. **P2.** Legacy addresses lose their distinct destinations. Line 371. **Path:** Someone follows a previously shared download link or desktop preview link. **Evidence:** traced `design/SPEC.md:15`, `site/walls.js:52-53`, `tools/browser/product.mjs:26-27,72-101`. Require `/#<design>` to reach that design’s downloads and `/#try-<design>` to reach its interactive desktop. Test direct entry, reload, fragment changes, history restoration, invalid fragments and the script-free fallback. Checking only the design name accepts both links landing in the wrong place.

8. **P2.** The new pages have no complete interaction contract. Lines 362–366, 370. **Path:** A visitor opens a design directly, switches designs, hides desktop furniture, enters full screen or encounters a failed image load. **Evidence:** traced `design/SPEC.md:7-19`, `tools/browser/product.mjs:18-57,94-101`. Specify which controls remain on each page, how tiles update the desktop, device previews and downloads, and how shared `desk.js` preserves existing behaviour. Require loading, failed loading, retry, retained previous pictures, full-screen refusal, Escape, focus restoration, theme switching and keyboard and touch operation. Test these on direct design routes and the homepage.

9. **P2.** Page acceptance can pass with missing or mismatched content. Lines 362–366, 370, 377. **Path:** A generated page has the correct title and sitemap entry but shows another design’s pictures, omits its story or colours, or has broken script-free downloads. **Evidence:** traced `design/SPEC.md:7-19`, `tools/website.py:59-69`, `tools/common/browser/check.mjs:19-24,101-102`. Require an independent manifest-driven enumeration of every route and its canonical URL, share metadata and actual share image, story, colours, device crops, both lights, sizes, system links, help and accessible names. Exercise each link and verify its destination without scripts. Require the checkpoint to fail on missing content and wrong-design substitutions, including when the generator omits both a page and its card.

10. **P2.** The pair archive check permits incorrect contents. Line 367. **Path:** The generator packages a resized cut, duplicated light, stale original or incorrect licence under plausible filenames. **Evidence:** traced `tools/website.py:37-40`, `tools/release.py:100-102`. Open each downloaded archive, require exactly the two distinct wide masters and the repository licence, and compare names and bytes against independent source files. Distinguish this archive from the existing release archive containing every size.

11. **P2.** The clock has no consumable measurement result or complete toggle contract. Line 372. **Path:** A visitor previews a tall design, switches light, changes phone proportions or wants to remove the clock. **Evidence:** traced `tools/views.py:43,140-151`, `tools/browser/product.mjs:111-129`. The current successful measurement returns `None, []` without the selected colour. Expose the qualifying colour and measured geometry from the owning measurement code, define deterministic selection when both qualify, and test the rendered clock against the actual three crops. Require an accessible on/off button, correct pressed state, keyboard and touch operation, and absence for designs without tall pictures.

12. **P2.** Release transition and missing-pack states are unspecified. Lines 366, 370, 374. **Path:** The website builds before 1.3.0 is published, a design has no published pack, or a visitor reads the new GNOME instructions while downloading an older ZIP. **Evidence:** traced `tools/website.py:57,66-68`, `release.json:2-12`, `todo/01-wallpapers/TODO-01-wallpapers.md:334`. Preserve version-appropriate instructions, expose only published files, retain ordinary picture downloads when packs are absent, and test previous-release, empty-release and missing-design states. Verify the transition after publication.

13. **P3.** The recommendation lacks a clear advantage over Dynamic Wallpaper Club. Lines 355, 367–368. Make the recommended download identify its dimensions, light, file size and why it fits, with an immediately visible alternative and a direct paired download. Test that a visitor can obtain the intended file in one action without guessing which resolution or format to choose.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

- Planned: gap 1, the threat model names visitors, their browsers and screens, and people on GNOME, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 2, the file that fits is defined with its fallback, and tried on more screens in both lights with its bytes, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 3, the keys stay with the line and the dialog, and two links do the same by touch, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 4, both files may be run as they come out of the archive and are started from Files, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 5, a window says what happened, also when the archive is not whole, and all that holds for the installer holds here, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 6, the release comes from the commit that was tested and is compared by design, system and checksum, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 7, the two old addresses lead to the downloads and to the desktop, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 8, what the page of a design shares with the first page works as there, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 9, a page that lacks something or shows another design makes the tests fail, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 10, the archive of a pair is compared byte for byte, for each design, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 11, the button of the clock takes it away again, and place and colour are measured in the check, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 12, a design without files for the systems keeps its pictures, and until 1.3.0 is public the typed commands hold, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
- Planned: gap 13, the file that fits says its pixels and its MB, in 5002eba4c614d0b37b76cdbb1722c695f460e3ac
