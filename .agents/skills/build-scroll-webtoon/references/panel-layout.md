# Panel layout guides

## Choose the source

Use the user's sketch or template directly when it clearly shows the intended boundaries. Do not redraw it to fit a preset. If it contains notes, state which text belongs in the art. A scan of an existing comic supplied only as a story source does not lock the layout.

When designing a guide, work from the story. For a discovery, try a wide establishing shot with a small detail inset, a quick pair of actions, then a pause and a large reaction. For a tall setting, a vertical scene can span two neighboring reaction panels. Avoid splitting long exchanges into narrow columns. For consecutive actions, record the state of each prop **before and after** the action (for instance, the sail stays loose until the knot is tied).

## Draw a guide

The agent writes one JSON file per image. The reader supplies no code. Use a working directory separate from finished images, for example `output/<title>/_layout/`. Paths below are relative to this skill directory. The helper uses Python 3 and Pillow. Prefer a bundled Python environment if available. If Pillow is absent, use an existing template or the text fallback below.

```sh
python scripts/panel_guide.py assets/discovery.json work/discovery.png
```

Copy and adjust the [example plan](../assets/discovery.json) for the current story. The [renderer](../scripts/panel_guide.py) creates a new PNG and prints each panel's coordinates. Use a fresh filename for revisions. Open the PNG before attaching it. Check that every intended frame is visible and no accidental overlap or hairline gap obscures the reading order.

- `size` is optional, in pixels, default `[800,1760]`. Match the desired output ratio.
- `panels` is an array in drawing order, back to front. Each entry has one key. Use percentages of the full canvas (0–100) from the upper left. X increases rightward and Y downward.
- `{"box":[left,top,right,bottom]}` draws a framed rectangle. Draw a smaller box inside another for an inset. Later frames cover earlier lines where they overlap.
- `{"polygon":[x1,y1,x2,y2,x3,y3,...]}` draws a convex frame. Walk the perimeter in order without repeating the first vertex. For a diagonal pair, leave a narrow parallel gap between their adjacent edges.
- `{"open":[left,top,right,bottom]}` counts a borderless moment and prints its intended area. It leaves the PNG unchanged. Specify its bounds and whether the scene is full bleed or isolated in white in the prompt. Unassigned gaps are pauses. A wholly borderless page needs no blank image.

## Transfer to the image prompt

Use the actual attachment order. Include the role of each reference and one sentence per moment with location, action, focal point and any dialogue. Repeat the important coordinates from the plan. Describe the reading order explicitly if it differs from drawing order. Example for the discovery plan:

```text
Image 1 sets identity and clothing. Image 2 is the current page layout.
Preserve its borders, the small inset, diagonal gutter and blank pause.
Image 3 is the previous segment for continuity of location, light and props.
Draw only these five moments, top to bottom, left to right within the pair.
1. Wide top frame. A courier notices a closed box. Leave its lower right clear.
2. Inside that frame, a paw peeks through a seam in the small inset.
3. Left of the diagonal, fingers lift the flap.
4. Right of the diagonal, a kitten looks up. No dialogue in either half.
Keep y=60–72% of the page blank white.
5. In the last wide frame, the courier hugs the kitten. One balloon at
upper right points to the courier and reads exactly "Found you!".
No planning labels, numbers or other text.
```

Without an attachable guide, put each frame's bounding box or polygon and parent/overlap relationship in the prompt. Keep user-provided positions. Replace all attachment references that no longer apply. Keep the style block, exact dialogue and continuity instructions.

## Check the result

Read the page at phone width first. Then compare the frame edges relative to the canvas and the ordered actions with the plan. Check the **first visible part** of a borderless figure, including hair and gestures. A guide cannot guarantee empty space. If an early reveal persists after the normal repair attempt, report it. When planning subsequent segments with flexible file counts, allow extra space or place the reveal in a separate segment with explicit leading space.
