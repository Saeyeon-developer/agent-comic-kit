---
name: build-scroll-webtoon
description: Turn a story, script, dialogue, or existing comic into finished mobile vertical-scroll webtoon images in a chosen or default art style, with an agent-designed panel layout or a supplied storyboard, sketch or blank panel template. Use for requests such as “draw this as a vertical webtoon,” “make a webtoon from an art style and story,” “adapt these comic panels for vertical scrolling,” or “continue or revise this scroll episode.”
---

# Build a Vertical-Scroll Webtoon

## Art Style and Story

- Follow the latest request and carry forward the agreed art style, characters, story, and scope. For a simple premise or plot outline, write the dialogue and scenes it needs. When adapting a supplied script or comic, preserve the source's event order, speakers, dialogue, reveals, and ending. Decide any elements the user delegated to you. Ask only if an essential source is unavailable.
- Read any project instructions in full before generating or editing images. Use the art style specified by the user, agreed for the episode, or set by the project. Read the latest version of any applicable art style file. If no style has been set, use the Markdown body of the [Base Art Style skill](../base-webtoon-style/SKILL.md). Include the applicable style text verbatim as a standalone art style block in each generation prompt. Give character details, scenes, and composition their own blocks. Apply the art style's rendering rules to characters, backgrounds, and props alike.
- Identify the role of each supplied image. Distinguish editing targets from references. A source comic supplies story content. A layout reference supplies geometry, reading direction and spacing. A rough storyboard can supply both if requested. Keep any explicit staging, balloon positions and file count. Use the user's designs and approved artwork for character appearances, clothes, props and settings.

## Panel design

- Design the panels yourself by default. If the user provides a panel design, preserve the specified layout and fill in only the open decisions. Do not request a layout or an approval round as a prerequisite.
- Plan for 3–4 panels per generated image, or 1–2 for a big reveal, complex action or long lines. Count each inset and independent borderless moment. Use 5 as a suggested maximum. At 6 or more, consider splitting at a natural break. Preserve the user's requested page count and layout regardless of panel count.
- For each image record the reading order and groupings (for example, four moments in three rows), main beat, panel boundaries, balloon space, and what must remain hidden until a scroll. Keep this plan consistent in the prompt and review. A file boundary alone does not delay a reveal.
- Where the layout is open, compare two arrangements briefly in the storyboard and draw only the chosen one. Pair quick actions on a shared row, place a detail inside its parent scene, or use one tall panel for a descent. Let movement motivate a diagonal. Keep repeated framing for deliberate comparison, comedy or stillness. Prefer a clear reading path over a quota of shapes.

## Vertical Storyboard

1. Put events in scroll order and identify the one thing the reader should notice first in each scene. Specify the speaker, exact source dialogue where supplied, visible action, camera angle, panel treatment, and where the next scene comes into view.
2. Vary shot size and camera direction during conversations. Decide what the reader should see in one viewport and what should emerge on the next scroll. A line can appear before the speaker's face, or a prop can appear before a character's reaction to it.
3. Use a short gap between a question and its immediate answer, and a wider gutter for silence or a reveal. Where they serve the scene, mix thin-bordered panels, tilted inserts, borderless figures in the gutters, and full-bleed scenes that fill the width. Guide the eye from each panel to its balloons and down to the next panel.
4. When adapting a page comic supplied solely for its story, restage and draw the shots anew. Break a source panel into distinct moments such as a question, a glance, and an answer when the pacing calls for it. Check screen direction and spatial layout so that the characters and action remain easy to follow across cuts.
5. If the requested scope allows, split a crowded source page into two or more images at natural pauses. Place file breaks after scenes or in transition gutters. If the same scene spans two files, match background tone and spacing at the adjoining edges.

## Layout references

- Attach a supplied design from the first generation. For agent-designed pages with important geometry (shared rows, diagonal borders, insets, overlaps or timed reveals), use the [panel guide workflow](references/panel-layout.md) to create and inspect a blank PNG and attach it with the prompt. Simple pages can use text alone. If a needed guide cannot be created or attached, describe the geometry explicitly and disclose the limitation.
- Assign each input by image number. The current layout controls panel shapes and spacing. Character sheets control identity. The previous segment controls continuity of clothing, props, lighting and scene geography. Specify each action and when a key prop changes state. Distinguish pauses from borderless artwork in blank areas. Exclude planning marks, labels and guide numbers from the art.

## Framing and Dialogue

- Reserve safe space around the edges in the storyboard. Keep every balloon's text, outline, and tail fully visible, with clear space on all sides. Stagger balloons vertically and aim each tail at its speaker so the order and speaker are immediately clear on a phone.
- For large borderless scenes, let background color, light, or large shapes fill the image to its edges. If an edge cuts across an expression, a hand that conveys an action, or the outline of an important prop, use a slightly wider shot or give that detail room in the gutter. Compose deliberate eye or hand inserts so their point of focus remains fully legible.
- Where a scene transitions to white space, avoid abrupt cuts through a character's head or motion. Pull the camera back slightly, let a silhouette extend beyond the panel border and finish in the gutter, or give the background color a natural edge. Make these adjustments scene by scene and keep the mix of framed and borderless panels.
- Include the exact wording and order of dialogue and labels in the generation prompt. Preserve words, quotation marks, and meaning when breaking up a sentence for pacing. Include only titles, page numbers, dialogue, and decorative text that belong to the supplied or agreed content.

## Generation and Delivery

1. For a webtoon production request, prepare the storyboard, then use image generation or editing tools to create the actual images. If the user asks only for a storyboard, script, or prompt, deliver it in the requested document format. Generate a single sample when requested. When asked to continue or complete the episode, work through the final image.
2. Generate each output file as a readable vertical-scroll segment in its own right. Use the same tall portrait size for the whole episode, matching the specified template or around 1:2.2 where the tool allows it. Attach the character references to every generation, along with the previous finished segment once there is one. Across connected segments, keep faces, hair, clothing, props, character positions, and the background palette consistent. Give each scene enough space to read comfortably on a phone and distribute long episodes across multiple images.
3. Before delivery, read the joined images at phone width. Check panel count separately from row count, including insets, overlap order, diagonal direction and the first visible clue after each pause. Compare actions, speaker attribution and prop states with the plan and character references. Check the dialogue for spelling, order, and omissions, the mobile reading flow, whether image edges cut off balloons or important action, continuity across images, and the number of deliverables. If an image has a clear defect, target the failed relationship or action in one edit or regeneration. Recheck the result and report any remaining discrepancy. For revisions, work on the specified segment and preserve continuity with approved staging and dialogue. Follow the user's request and project instructions for regeneration, archiving, and replacing existing output files.
4. Save the finished files in order at the requested location, or in the project's established output folder. If neither exists, use `output/<title>/`. Use names such as `01-1`, `01-2`, and `02` to make the reading order clear, and keep source files intact. Open the saved outputs and verify their location and count before reporting completion. If any images could not be generated or saved, identify the affected segments.
