---
name: template-deck-fill
description: Fill a course-provided PPTX template (10.384 journal club / final project) with report text and figures via python-pptx, no font or theme changes; revising such a deck after his feedback; writing the companion study-notes document (background per slide, pictures, likely questions). Outputs PPTX + per-slide Quick Look preview + build script (+ .docx notes).
---

# Filling a provided PPTX template with report text and figures

Use for "create slides from the report using this template", "paste into the template, same organization", and later edit rounds on that deck. Not for the one-slide speed journal (that is `paper-slide-deck`, HTML/pptxgenjs). Verified 2026-12-07: 10.384-584 Journal Club template (16 slides, MIT red theme, 13.33×7.5 in) filled from the scComplete-seq report, 29 slides, then revised to 25 over four feedback rounds, plus a 12.9k-word notes .docx.

## Standing requirements (Anant, 2026-12-07)

- Template untouched: no font, theme or master changes; text goes into the template's own placeholders, figures pasted as pictures, template section order kept. An extra section (e.g. "Extension Results") only where he says.
- Body text as real bullets, never plain paragraphs (he sent the first draft back for this). Lists of questions as an auto-numbered list.
- Title slide: title + authors + journal/DOI + name/date only; he removed the "Platform:" line.
- First draft was too method-heavy: he cut the pre-processing slide, the "how figures are visualised" slide and that whole section, the per-gene follow-up slide, and asked for the intro as **problem slide → result slide**. Start with the report's figures and findings; keep QC/pipeline detail in notes unless asked.
- **Slide voice (rounds 3–4, "make it how I speak"):** short plain sentences, one idea per bullet, no stat-speak. The slide carries only the report's major conclusions; fold changes, ρ, q-values, cell counts, thresholds and per-class shifts go to the speaker notes (he called a bullet of "|ρ| ≤ 0.24 vs 2–4-fold swings" unreadable). The only numbers that stay on a slide are ones that *are* the conclusion (e.g. r = 0.97; 50 up / 19 down). Drop number tables from result slides and enlarge the figure; a backup table slide for Q&A is fine. Short titles that say what the slide is actually about ("Figure 2D: my replication matches the paper"; Ext. B was about RNA classes vs phase, not cell lines). **Title only — no bold headline/subtitle under the title, and no one-line takeaway bullet** (round 4 reversed round 3's bolded-takeaway rule: "they detract more than help"; `content_slide(..., takeaway=False)`, body paragraphs all lvl 1). Put the takeaway sentence in the notes as "Bottom line: …" instead.
- **Wording:** American spelling (artifact, color, labeling, leukemia); define platform jargon in plain words or avoid it — he did not know what "10x Chromium" was, so the deck says "standard scRNA-seq" and the paper's term appears only in a quoted figure label. Run a regex sweep for British spellings over `build.py` before each delivery.
- **Replicated panels side by side with the paper's original** on every replication slide (his crop at ~3.3 in next to the 4.2 in replication). Read the paper's legend before captioning a panel as "the same as" the paper's: the authors' Supp. Fig. S9 pools the three lines, so the per-line split was my addition and the slide had to say so.
- Every number from the report's tables/`summary.json`; paper panels credited in italic 11 pt captions; remind him to reword in his own voice (course AI policy) and to fix the placeholder date.

## Procedure

1. **Stage and inspect.** Copy template, report (`.tex` and `results/` PNGs; the .tex table fragments feed speaker notes and the backup table slide) and the paper PDF into `.openclaw/tmp/<job>/{tpl,report,figs}`. Unzip the template; dump per slide the placeholders (type, idx, xfrm in inches), per layout the name and `lstStyle` sizes, and the master `bodyStyle` (`lnSpc`, `bu*`). Completion: you know which layout each template slide uses and the font size of every placeholder level. (10.384 template: content layout "Title and Two column List" = title 22 pt red bold, description ph idx 2 = 19 pt bold lvl1 / 14 pt lvl2, two 14 pt column phs idx 1 and 10; dividers "Section Divider – Red".)
2. **Map the report onto the template order**, one content slide per figure plus strengths/weaknesses (platform, overall), conclusions, discussion. Cut figure panels from his own paper PDF with pymupdf at 4× between caption blocks; re-view every crop and white out leaked neighbour labels with Pillow (`ImageDraw.rectangle`).
3. **Build with python-pptx** (installed 2026-12-07 in `~/.pyenv/versions/3.14.6/bin/python`, 1.0.2). Start from `~/Downloads/10.384_scComplete_project/slides/build_slides.py` — its helpers (`content_slide`, `add_table`, `divider_slide`, `set_bullet`, `set_shape_lines`, height estimator, reorder/cleanup) encode every fix below; rewrite only the slide content. Rules it embodies:
   - Title slide: replace run text in place (keeps italics on the journal run); delete unwanted template shapes by removing the element; widen the title box to ~12.8 in and keep the title ≤ ~36 chars at 42 pt or it wraps into the author line.
   - Content slides: `add_slide(layout)`, remove the unused column placeholders (idx 1, 10) or they render as prompts; every body paragraph is lvl 1 (the lvl-0 19 pt headline is unused since round 4).
   - The layout sets `buNone` and the master forces 24 pt fixed line spacing on lvl 2+: on every lvl-1 paragraph set `line_spacing = 1.0`, `marL` 0.27 in / `indent` −0.2 in, and an explicit Arial `buChar •` (`buAutoNum arabicPeriod` for numbered lists). Without the spacing fix 14 pt text renders at 1.7× pitch and overflows.
   - Reorder: compute `slide_id`s before emptying `prs.slides._sldIdLst` (`slide_id` raises "matching slide_part not found" afterwards); drop unused template slides with `prs.part.drop_rel(rId)`.
   - Place images by width and compute captions/tables below them from the PNG aspect ratio; keep everything above y ≈ 6.85 in (footer strip). The text-height estimator is advisory; the render is the check.
4. **Render every slide**: [render.py](render.py) (`python render.py deck.pptx out/render`) writes a one-slide PPTX per slide and runs `qlmanage -t -s 1600` (Quick Look renders slide 1 only). Run it in the foreground with `timeoutMs` ≥ 240000 — `nohup … &` from the shell tool died when the call returned. Build a PIL contact sheet, then `view_image` any slide that looks tight. Quick Look draws text ~5% wider and table rows ~15% taller than nominal; it also indents `buAutoNum` first lines to the next 1 in tab (preview artefact, PowerPoint does not). Completion: no element crosses the footer, no caption/image/table overlaps, no leaked panel letters.
5. **Check and deliver**: `unzip -tq`; slide count = notes count; regex `ppt/slides/*.xml` for template prompts ("Draft Text", "Your Name", "Presentation Date", "Maximum character", "Click to add") and for any phrase he asked removed. Preview PDF: pymupdf `new_page` + `insert_image` per render (PIL's PDF save failed with `KeyError: 'JPEG'`). Copy PPTX, preview PDF and `build_slides.py` to `~/Downloads/<project>/slides/`. Reply: MEDIA lines, slide order by section, the caveats in Standing requirements, and that PowerPoint itself was not opened (none installed).
6. **Edit rounds**: copy `build.py` to `build_vN_backup.py`; small lists → a Python patch script with `assert src.count(old) == 1` per replacement; a wholesale language rewrite → write the slide-definition block as a fragment file and splice it between the INTRODUCTION and `order + cleanup` markers (one script per round, kept in the job folder). Rebuild, re-render all slides, re-run step 5 with the removed phrases/numbers added to the stale-phrase list. Keep one defining bullet for terms later slides depend on (e.g. S/L libraries) when he removes the slide that introduced them, and say so.

## Companion notes document

When he asks for a notes file to answer questions from (paper methodology at the top, then per-slide background with pictures, "why this test" reasoning, likely questions), build it as a .docx per [notes-document.md](notes-document.md) and deliver it in the same folder.

## Pitfalls outside the deck

- PMC figure pages block curl/`web_fetch` (recaptcha); crops from his own PDF of the paper were better anyway. If an image must come from PMC, the managed Chromium loads the page and `browser-page-reading` (decision rule 3) shows how to read the CDN `img src`.
- `write`/`edit` may be absent as globals in a given exec; `catalog.search("write file")` / `catalog.search("edit file text")` returns callable handles.

## Completion check

- Deck opens from the template's own masters (no new theme/fonts in `ppt/slides/*.xml` beyond Arial), every slide viewed after the last edit, stale-phrase and British-spelling scans clean, no lvl-0 paragraphs or bolded takeaway runs left, files in `~/Downloads/<project>/slides/`, inbox note appended.
- Notes .docx (when requested): every slide with content has an entry, every image path resolved, credits list only images actually used.
