# agent-comic-kit

Agent skills that turn a story, script, or existing comic into a vertical-scroll webtoon.

## Setup

You need an agent that can generate images, such as Codex.

1. Clone this repository and open the folder in Codex. The skills load automatically.
2. Attach your character sheet and describe the story. For example:

   > Use build-scroll-webtoon to make a two-image webtoon with this character. She walks into a dessert café, orders strawberry cake, and loves the first bite.

To use the skills in another project, copy both folders from `.agents/skills` into that project's `.agents/skills` folder. Claude Code reads skills from `.claude/skills` and needs a separate image generation tool.

## Webtoon workflow

1. Choose an art style for your webtoon.
2. Create character sheets for your cast in that style.
3. Plan the storyboard.
4. Generate the webtoon with the [`build-scroll-webtoon` skill](.agents/skills/build-scroll-webtoon/SKILL.md).
5. Review the results, give feedback, and regenerate as needed until the webtoon is complete.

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
