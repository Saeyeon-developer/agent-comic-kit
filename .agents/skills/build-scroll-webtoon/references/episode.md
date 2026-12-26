# Preparing an episode for GPT Image

Use this helper to carry a storyboard through generation, revisions and phone-width review. The agent writes the plan, calls the image tool and saves the results. The helper runs locally with Python 3.9+ and Pillow. It makes no network requests. If it is unavailable, keep the same reference order, reading direction and checks in a manual prompt.

## Write the storyboard

Save UTF-8 JSON outside the new production folder. Keep paths to image inputs relative to this JSON file or absolute. Retain this file for future changes. Use only project inputs intended for generation.

```json
{
  "title": "The first bite",
  "direction": "ltr",
  "continuity": "A red cake plate and a silver fork. Leave one bite missing after the fork lifts.",
  "segments": [
    {
      "id": "01",
      "scene": "Café counter in morning light. Pair the quick actions, then linger on the smile.",
      "rows": [2, 1],
      "panels": [
        {"action": "Close-up. Lift the fork with a bite of cake."},
        {"action": "Side view. Take the first bite."},
        {
          "action": "Smile. The fork is empty.",
          "dialogue": [{"speaker": "Guest", "text": "맛있다!", "placement": "beside the face"}]
        }
      ]
    },
    {
      "id": "02",
      "panels": [
        {"action": "Top view of the last crumb.", "frame": {"box": [5, 3, 95, 35]}},
        {"action": "The guest looks up to order again. Isolate the figure on white.", "frame": {"open": [0, 55, 100, 100]}}
      ]
    }
  ]
}
```

- Required fields are `title`, `segments`, each segment's `panels` and each panel's `action`. Put segments and panels in **story order**. IDs default to `01`, `02` and so on. Use unique digit groups such as `03-1` for split files. IDs do not sort the story.
- Use `"characters": [{"name": "Guest", "path": "guest.png"}]` for sheets. A simple array of paths also works. For a continuation set `previous` to the last approved image from the earlier episode. It is attached only to the first segment. Subsequent segments follow the immediately preceding image.
- Use `continuity` for fixed traits and `scene` for segment-specific changes, staging, forbidden early clues and white pauses. The default `size` is `[800,1760]` for the guide and requested aspect ratio. Actual image dimensions can vary.
- The latest Base style body is inserted verbatim at preparation time. To override it, set `style` to the complete agreed style text. Keep it separate from actions.
- Set `direction` to `ltr` (default) or `rtl`. Only the positions of automatically paired panels change. For fixed frames or sketches, assign actions to the intended physical positions in reading order. Describe staging explicitly in the action when needed.
- Keep `dialogue` in reading order. Each entry has exact `text`, optional `placement`, and a required `speaker` for a balloon. Other `kind` values are `caption`, `sfx` and `label`, with optional speaker. Include every intended inscription. Omit the list for a silent panel. No title is printed automatically.

Choose one layout per segment.

1. For equal-height rows, set `rows` to the number of panels in each row, one or two. Omit it for single stacked panels. The first beat of a pair goes on the right in RTL.
2. For custom angles, insets, pauses or reveals, give every panel a `frame` with one [guide shape](panel-layout.md). Coordinates are absolute percentages from the top left. Describe overlaps in the actions. An optional integer `layer` controls drawing order, lower first, default 0. Ties follow story order. An entirely borderless segment gets no blank attachment.
3. For a user sketch, set `template` to its path. Omit `rows` and `frame`. Specify the location of each beat and which marks to omit. The original is passed directly to the image tool.

## Generate in order

Example commands run from the skill directory. Replace the paths with the project's actual locations.

```sh
python scripts/episode.py prepare work/story.json output/episode
python scripts/episode.py next output/episode
```

1. Prepare once in a **new** folder. Review the prompts and open the guides in `_work/`. Correct any conflict with the supplied art or script before drawing. For a changed plan, prepare in a fresh versioned folder and carry forward only approved, unchanged pages.
2. Run `next`. Check the returned `prompt` and inspect the referenced images in the listed order. Sheets come first, then the current layout when present, then the previous finished page. Send the prompt and ordered paths to the image tool, omitting the reference argument when empty. If the tool requires different attachments, update the role numbers to match. The `output` path is a save destination for the agent, never an input to the generation call.
3. Inspect the generated result. Save the PNG at `output` without overwriting an existing file. Repeat `next` until it reports `complete`. Resume the same way after an interruption. This checks decodable PNGs in plan order. It cannot judge the content or tell whether an older page still matches a revised story. Resolve missing references or broken files before continuing. Keep `_work/queue.json` private because it includes local paths.

## Review and revise

Open `_work/review.html` alongside the finished images in the parent folder. It works offline. Reload after saving new pages. Read the joined sequence first, then toggle the planned frames to compare boundaries. Dashed outlines mark borderless areas. A supplied sketch needs direct comparison. Check the active segment's panel actions, dialogue and speakers. Copy any notes before reloading or closing the tab. Notes are kept in memory only.

```sh
python scripts/episode.py measure output/episode/01.png output/episode/02.png
python scripts/episode.py revise output/episode 02 "Change only the fork in panel 2. It must be empty."
```

- `measure` reports consecutive rows where more than 99% of pixels exceed 240 in all RGB channels. Runs are listed as height percentages and rounded pixels at 360 px width, excluding runs that round to zero. Use it on opaque images to compare planned and visible white space. White artwork can count as a gap. Always check the first visible clue by eye.
- `revise` appends the current page as the numbered edit target. Inspect it and use the returned prompt and references for a focused edit. Save the candidate under the suggested unused `_work/*.rev-*.png` name. Recheck against the original and neighboring pages. Keep approved originals intact unless replacement is requested. When adopting a revision, archive the original first, then use the selected version at the canonical path before continuing with the next segment.
- Deliver the final images and the local review link. If moving the review, keep its position one directory below the PNGs. Report any remaining inconsistencies. The review page includes story details and is intended for production use.
