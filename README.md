# agent-comic-kit

Agent skills that turn a story, script, or existing comic into a vertical-scroll webtoon.

## Setup

You need an agent that can generate images, such as Codex.

1. Clone this repository and open the folder in Codex. The skills load automatically.
2. Attach your character sheet and describe the story.

   > Use build-scroll-webtoon to make a two-image webtoon with this character. She walks into a dessert café, orders strawberry cake, and loves the first bite.

To use the skills in another project, copy both folders from `.agents/skills` into that project's `.agents/skills` folder, including the scripts, assets and references inside. Claude Code reads skills from `.claude/skills` and needs a separate image generation tool.

## Panel layout

**The agent designs the panels by default.** It chooses framing, reading order and spacing from the story. If you have a composition in mind, attach a rough storyboard or a blank panel design. This can help the image model follow your intended layout more closely. Point out any elements that must stay fixed.

| Input | Example request |
| --- | --- |
| Story and character sheet | “A courier hears a noise in a box, lifts the lid and finds a kitten. Choose the panels and give the last reaction room to breathe.” |
| Same story and an optional [panel template](.agents/skills/build-scroll-webtoon/assets/discovery.png) | “Keep my five frames. Put a paw in the inset, the hand and kitten on opposite sides of the diagonal, and the hug below the long gap.” |

Start with **3–4 panels per generated image**. Allow 1–2 for a reveal or a long exchange. Count insets and separate borderless moments. We suggest up to five panels for comfortable phone reading. With six or more, consider splitting at a pause. For example, an eight-panel sequence can show a toy boat being repaired in four panels, then its first trip across the water in four more. If you need one image, say so and the agent will keep that format.

For precise layouts the agent can draw a blank PNG with the optional [guide helper](.agents/skills/build-scroll-webtoon/references/panel-layout.md) using Python 3 and Pillow. You can also attach your own template or use text alone. Check the finished page at phone width, especially where a borderless figure first appears. See the [layout experiments and production notes](docs/webtoon-direction.md).

## Webtoon workflow

1. Choose an art style for your webtoon.
2. Create character sheets for your cast in that style.
3. Give the [`build-scroll-webtoon` skill](.agents/skills/build-scroll-webtoon/SKILL.md) your story and any layout preferences.
4. The agent plans the storyboard, generates each image and checks the reading order, dialogue and continuity.
5. Review the episode and request changes to individual segments as needed.

The workflow uses the [Base Art Style prompt](.agents/skills/base-webtoon-style/SKILL.md) by default. To use your own art style, include its prompt in your request.

Finished images are saved in `output/<title>/` unless you choose another location.

## Example webtoon

> **Zero-shot example.** The artwork was generated from a storyboard and a character sheet without human feedback on the images.

![Lumi enters a dessert café, spots a slice of strawberry cake, and orders it.](example-webtoon/01-1.png)

![Lumi takes the cake to a table, tries a bite, and smiles.](example-webtoon/01-2.png)

<sub>Lumi is an original character owned by Saeyeon-developer. The example images are shown for demonstration only and are **not** covered by this repository's Apache-2.0 license. Do not reuse them or the character without permission.</sub>

## References

If you need help choosing an art style or creating character sheets, see these repositories.

- [Nokryong Image Styles](https://github.com/nokryong/nokryong-image-styles) for art style prompts
- [Character Design Sheet](https://github.com/Saeyeon-developer/character-design-sheet) for creating character sheets

## Legacy version

The previous CLI-based workflow and its files are available in the [legacy snapshot](https://github.com/Saeyeon-developer/agent-comic-kit/tree/5e0e8d6b1d5a1a6e05268cac44c4722696cea3c7).

## License

[Apache License 2.0](LICENSE), except for the example images and the Lumi character.
