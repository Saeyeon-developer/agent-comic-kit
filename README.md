# agent-comic-kit

> **Legacy version**
>
> The previous CLI-based workflow and its files are available in the [legacy snapshot](https://github.com/Saeyeon-developer/agent-comic-kit/tree/5e0e8d6b1d5a1a6e05268cac44c4722696cea3c7).

## Webtoon workflow

The webtoon production skill has been simplified. Follow these steps to create a webtoon.

1. Choose an art style for your webtoon.
2. Create character sheets for your cast in that style.
3. Plan the storyboard.
4. Generate the webtoon with the [`build-scroll-webtoon` skill](.agents/skills/build-scroll-webtoon/SKILL.md).
5. Review the results, give feedback, and regenerate as needed until the webtoon is complete.

The workflow uses the [Base Art Style prompt](.agents/skills/base-webtoon-style/SKILL.md) by default. To use your own art style, replace the default prompt with one that describes the look you want before generating your webtoon.

## Example webtoon

> **Zero-shot example.** The artwork was generated from a storyboard and a character sheet without human feedback on the images.

![Lumi enters a dessert café, spots a slice of strawberry cake, and orders it.](docs/images/lumi-dessert-cafe/01-1.png)

![Lumi takes the cake to a table, tries a bite, and smiles.](docs/images/lumi-dessert-cafe/01-2.png)

## References

If you need help choosing an art style or creating character sheets, see these repositories.

- [Nokryong Image Styles](https://github.com/nokryong/nokryong-image-styles) for art style prompts
- [Character Design Sheet](https://github.com/Saeyeon-developer/character-design-sheet) for creating character sheets

## License

[Apache License 2.0](LICENSE)
