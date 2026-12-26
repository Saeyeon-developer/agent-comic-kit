# Panel design and image generation for vertical webtoons

**December 26, 2026 · Episode preparation, reading direction and phone-width review**

[Production skill](../.agents/skills/build-scroll-webtoon/SKILL.md) · [Panel guide instructions](../.agents/skills/build-scroll-webtoon/references/panel-layout.md) · [Example template](../.agents/skills/build-scroll-webtoon/assets/discovery.png)

## Production guidelines

1. The agent designs the panels from the story and character references. When the user supplies a rough storyboard or panel template, preserve the specified composition and reading order. Design only the parts left open.
2. Start with **3–4 panels per generated image**, with a suggested maximum of five. Count each inset and independent borderless moment. Use one or two panels for a long exchange or an important reveal. At six or more, look for a natural break. Honor the user's requested image count and layout.
3. When placement matters, draw a blank guide and attach it to the image prompt. Assign the current guide to geometry, character sheets to identity and the previous segment to continuity of clothing, props and setting. Describe where a borderless scene begins and which areas must stay empty.
4. Read the joined images at phone width. Check panel and row counts, changes in characters and props, dialogue and speakers, and the first visible clue to each reveal. Make one targeted repair for a clear defect, then report remaining issues.

The suggested panel count leaves room for dialogue and action. It applies to each generated image. The episode can contain as many images as the story needs. The tests below produced usable layouts with six or more panels and also showed placement errors with three.

## Pilot 1 · Does a blank guide improve placement?

We used the built-in `image_gen` tool to draw the same five-panel storyboard twice per condition. All four images preserved the inset, diagonal split, event order and dialogue. With coordinates in the prompt alone, neither image placed all ten measured boundaries within three percentage points of their targets. With a blank guide attached, both images met that tolerance.

In a separate four-panel test, we supplied a new guide and the previous finished page. The panel structure held, but the borderless character appeared at 59.7% of the page height instead of the intended 68%. The story and references changed between tests, so these results cannot isolate the effect of panel count. We also did not compare human-designed guides with agent-designed ones.

## Pilot 2 · Panel count and readability

We used one character sheet, the Base style, 1:2.2 portrait guides and an eight-beat story about repairing a toy sailboat. Each page showed the first three, four, five, six or eight beats. We generated one silent page and one page with a short Korean line per panel at each length. We reviewed all ten first attempts without corrections.

| Panels | Panels per row | Largest error, silent | Largest error, dialogue |
|---|---|---:|---:|
| 3 | 1+2 | 2.96 pp | 3.71 pp |
| 4 | 1+2+1 | 2.07 pp | 1.66 pp |
| 5 | 1+2+2 | 2.06 pp | 2.49 pp |
| 6 | 1+2+2+1 | 2.37 pp | 4.28 pp |
| 8 | 1+2+2+2+1 | 3.50 pp | 2.10 pp |

All ten pages preserved the panel count, grouping and direction of the diagonal in the second row. We measured the top and bottom of each row on both sides of the page as percentages of canvas height. Seven pages placed every measured edge within three percentage points (pp) of its target. This test covered different edges from those measured in Pilot 1.

At 360 px wide, the eight-panel dialogue page and its two-page alternative were both readable. Splitting the sequence into four panels per page made expressions and lettering larger. It also took two generations and increased the scrolling distance from about 792 to 1,584 px.

In some five-panel results, the sail looked fastened before the character tied it. A piece of the broken mast appeared to float in the silent six-panel result. Check prop states separately from frame placement.

Each condition covered a single example from one script. Frame sizes and story length changed with panel count. The results do not establish a steady decline in accuracy as panel count rises or predict performance with long dialogue, complex action or other genres.

## Pilot 2 · Reference combinations for the final four panels

We kept the character sheet and the last four story beats fixed, varying whether we attached a guide and the previous finished page. We left the hull color out of the follow-up prompt.

| Guide | Previous page | Largest vertical error | Hull |
|---|---|---:|---|
| No | No | 2.26 pp | Natural wood |
| No | Yes | 2.16 pp | Red with a white stripe |
| Yes | No | 2.28 pp | Natural wood |
| Yes | Yes | 1.66 pp | Red with a white stripe |

All four images followed the layout. Only the two with the previous page attached preserved the hull's color and stripe. The new page used the same arrangement as the previous one, so this test does not resolve what happens when the two layouts conflict.

The original images, prompts, measurement scripts and comparison views are local to `experiments/layout-pilot-01/` and `experiments/panel-count-01/`. Both directories are excluded from Git.

## Selectable reading direction

The [episode helper](../.agents/skills/build-scroll-webtoon/references/episode.md) and production skill use the same horizontal reading order, independent of the language or country associated with the work.

| User request | Order of panels and balloons within a row |
|---|---|
| No preference or “Start on the left” | Left to right (LTR, default) |
| “Start on the right, as in Japanese manga” | Right to left (RTL) |

Both modes keep vertical scrolling and top-to-bottom scene order. Carry the selected direction through storyboarding, guide design, image prompts and review. Treat text direction inside each balloon separately. Compose the artwork for the intended order and preserve the orientation of the finished image.

In an automatic layout, `rows: [2, 1]` places the café's fork on the left by default and on the right in RTL mode. In both layouts the reader sees the fork first, the bite second and the smile below. The [offline tests](../tests/test_episode.py) check the ordered prompts and coordinates. Explicit frames and supplied sketches stay fixed. For symmetric frames the two blank guides are identical. The numbered prompt and review overlay distinguish the actions.

## Pilot 3 · A letter to the moon

We tried the [rabbit courier story](moon-mail/episode.json) with the built-in GPT image tool and a new character sheet. In the first LTR page, the matte seal appeared on the left and lit up on the right. A separate RTL generation put the matte seal on the right and the glow on the left. Both kept the Korean line legible. The first trial used English action descriptions and the later RTL trial used Korean descriptions with explicit row and side labels. This is a workflow check, not a controlled comparison.

The next LTR page used the same sheet, a different guide and the previous finished page. The envelope, hill, lighthouse and sunset carried across. The second shot was a full-body view instead of the requested close-up. A targeted edit corrected the shot. At a reading width of 360 px, `episode.py measure` found 81 px of near-white rows before the final moon scene on the first attempt and 87 px after the edit, short of the planned 111 px. The final sky began close to the intended 62% mark on both attempts. Check the leading and trailing edges of a pause separately.

## Further validation

- Repeat the conditions with other scripts and longer dialogue. Record first-attempt passes separately from repair counts.
- Test major layout changes between segments, figures crossing frame boundaries, and combinations of overlaps and borderless scenes.
- If spacing errors recur, compare generating a borderless scene separately and setting the gap during assembly. The current helper draws blank guides. It does not assemble finished artwork.

## Storyboarding and the original example

Mark **which panels belong together and which should appear later**. For example, connect the fork and first bite quickly, then let the reader pause before seeing the reaction. Preserve this choice in the storyboard, prompt and review.

### Observations from revision `8c1006b`

- [Café page 1](../example-webtoon/01-1.png) moves from an entrance to a glance, a cake and an order. The establishing shot and the close-up have distinct roles. Even with the border removed around the cake, all four scenes span nearly the full width.
- [Café page 2](../example-webtoon/01-2.png) uses five rows for the tray, the table, the fork, the first bite and the smile. The character's hair extends into the final gap. All nine panels across the two images occupy separate rows. This observation describes the example only.
- The gaps from table to fork, fork to bite and bite to smile contain 12, 10 and 24 consecutive near-white rows respectively. In the 846 px wide original, a row qualified when more than 99% of its pixels exceeded 240 in every RGB channel. At 360 px wide those gaps become about 5, 4 and 10 px. The last gap is longer, yet the hair appears early. This method cannot distinguish a white background from a pause or measure perceived time.
- The original skill discussed gaze, shot size, gutters and borderless art. It lacked a consistent way to record panel groupings and check them against the finished page.
- The [legacy CLI layout function](https://github.com/Saeyeon-developer/agent-comic-kit/blob/5e0e8d6b1d5a1a6e05268cac44c4722696cea3c7/comic/layout.py) assigned the same left and right coordinates to every slot. Adjusting height weights alone would retain the stacked rows. The [Base style](../.agents/skills/base-webtoon-style/SKILL.md) governs linework, proportions, color and shading and remains unchanged.

## Restaging the five café panels

Keep the beats, sequence, dialogue and canvas from the second café image. This example reads left to right within a row.

| Panel | First point of interest | Composition | Review |
|---|---|---|---|
| 1 | Hands receiving the tray | Shallow, wide point-of-view shot | Do the plate and fork stay on the same sides in the next shot? |
| 2 | Setting the tray on the table | Show the space and draw the eye down to the plate | Is the change of location clear? |
| 3 | Cake on the fork | Small silent panel on the left | Is the missing bite visible? |
| 4 | Fork reaching the lips | Slightly larger and lower on the right of the same row | Do the two panels overlap vertically? Are the eyes and mouth legible? |
| 5 | Reaction to the taste | A large borderless scene after a pause, with the balloon beside the face | Is the line intact? Is the cake still missing a bite? |

### Choosing an arrangement

Pair panels 3 and 4 for a quick action. To show the setting and detail together, inset panel 3 in the lower right of panel 2 and give panel 4 its own frame. Angle the divider only when it follows the rising fork. If the inset looks like a simultaneous detail and confuses the timeline, return to a shared row.

### A short pause versus a delayed reveal

At 360 px wide, the second file is about 791 px tall. A 360 × 800 viewport aligned with its top can show the entire image. Redistributing the existing space can create a pause, but the smile would still be visible. For a delayed reveal, inspect the joined sequence from the intended starting position and add enough distance to move the first clue below the viewport. Splitting a file alone leaves the visible content in place.

### Other scene types

| Story purpose | Arrangement to try | When to simplify |
|---|---|---|
| Two failed attempts followed by discovery | Repeat width and camera twice, then isolate a small silent reaction | Keep the two wide shots if the difference in movement is hard to see |
| An argument | Stagger short replies and give the decisive line the full width | Separate long lines or exchanges with ambiguous speaker order |
| Looking down from a height | Use one tall shot with the person above, distance in the middle and the subject below | Use two shots if distance adds little |
| Discovering a clue in a hand | Overlap an unused part of the main frame with a small close-up | Give the clue its own frame if it is too small or appears too early |
| A sudden entrance | Follow a small reaction with a large close-up and a silhouette crossing the frame | Reduce the overlap if it obscures eyes, mouth, balloon tails or hand gestures |

## References and limitations

- [WEBTOON CANVAS on previewing episodes](https://webtooncanvas.zendesk.com/hc/en-us/articles/42850360989076-Preview-Episodes-Before-Publishing) recommends reviewing text, panel order, spacing and pacing on mobile. The viewport sizes above are examples for this project.
- [An Analysis of Continuous Vertical Expansion in Webtoon Scroll Panels](https://scholar2.pusan.ac.kr/en/resources/01a193c4-0d33-7f9d-b5f5-a40d34fa1ced) discusses how tall panels convey distance, delay and emotional intensity.
- [Neil Cohn's study of comic page navigation](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2013.00186/full) found that even empty panel layouts can influence reading order. Its English-language page experiments leave room for reader testing in Korean scrolling comics.
- OpenAI's [image prompting guide](https://developers.openai.com/api/docs/guides/image-prompting) covers assigning roles to references. The [image generation guide](https://developers.openai.com/api/docs/guides/image-generation) describes limits on precise placement. These pilots cannot establish general success rates or costs across projects.
