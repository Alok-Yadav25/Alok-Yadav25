# Intelligence, Engineered.

A digital exhibition of intelligent systems. The visual identity combines
editorial typography, technical diagrams, quiet color and generous space.
The profile is a GitHub README, with no application runtime.

## Visual system

- Dark: graphite `#08090D`, elevated `#12141C`, secondary surface `#1B2035`.
- Light: warm paper `#F5F5F0`, white surfaces and pale project-specific washes.
- Violet `#8B7CFF` and lavender `#C4B5FD` connect the sections; champagne
  `#D6BA8B` marks small details. Light accents are deliberately darker.
- Primary and secondary text meet a 4.5:1 contrast target against the core
  surfaces. Muted tokens are reserved for geometry, not body copy.
- Rounded panels use an 18-unit radius, 26–32-unit internal gutters and thin
  borders. The hero uses a 1200 × 420 desktop canvas and a 600 × 520 phone canvas.

Inter provides the outlined, light-weight hero lettering. Cormorant Garamond
Italic supplies the editorial headlines. Both are bundled under the SIL Open
Font License, with full license notices in `assets/fonts/licenses`. Only selected
headlines are outlined. Supporting SVG text uses reliable local system font
fallbacks. Native Markdown, descriptive alt text, SVG titles and descriptions
preserve essential information. Nothing requests remote fonts.

## Collections and visual stories

| Collection | Project | Original conceptual illustration |
| --- | --- | --- |
| Live products | CODEATLAS | Isometric code modules connected by dependency signals |
| Live products | AUTOMATA | Branching workflow nodes and execution paths |
| Live products | GENESIS | Layered terrain, small structures and moving ecosystem markers |
| Live products | Reversed | Original and branching execution timelines with rewind geometry |
| Engineering | REVIVA | Diverging illustrative curves and a controlled model lifecycle |
| Engineering | DevPilot | Investigation, a bounded patch and verification stages |
| Engineering | VEIL | Offset image planes and concealed pixel patterns |
| Engineering | NEXUS | Connected evidence nodes and an orbital knowledge motif |
| Engineering | ORBIT | A globe, orbital paths and satellite markers representing educational orbital models |

The first collection has four individually linked deployment cards. The second
has five individually linked public repository cards: a full-width REVIVA panel,
then DevPilot / VEIL and NEXUS / ORBIT. Cards wrap naturally; no README grid CSS
is used. Both collections remain visible without expandable sections.

The nine drawings are conceptual illustrations, not application screenshots or
performance evidence. No dashboard values, uptime numbers or usage claims are
embedded. Authentic public landing-page screenshots were inspected during the
audit and are retained locally for QA rather than mixed into the artwork.

## Motion and static behavior

Entrance motion lasts 1.2 seconds and settles. The orbital motif rotates over
30 seconds, signals progress over 22 seconds, nodes breathe over 18 seconds,
and image planes drift over 24 seconds. Only selected geometry moves.

Content starts visible. With no CSS, all text and geometry remain present.
`prefers-reduced-motion: reduce` disables every optional animation. No scripts,
hover promises, scroll effects, fake controls or embedded external images are
used in the README artwork. Each apparent card CTA has a real enclosing link.

## Responsive and theme behavior

Every project has four variants: desktop dark/light and compact dark/light.
Hero, section headings, philosophy, toolkit and closing have corresponding
variants. The wide REVIVA card and full-width panels switch to compact layouts
at 1100 viewport pixels; naturally wrapping regular cards switch at 600 pixels.
This accounts for GitHub's sidebar reducing the actual content area.

`<picture>` selects variants using supported media queries. Browser color
preference can differ from a visitor's manually selected GitHub theme. Every
asset therefore contains its own complete, high-contrast surface. Both
mismatched combinations are also usable; media queries cannot reliably read
GitHub's account theme setting from inside an image.

The signature orbital-node geometry repeats in the hero, small capability
symbols, connected philosophy panel and closing. Original inline line icons
represent engineering domains; no third-party icon set or brand mark is used.

## Contribution calendar addition

A green isometric activity grid now follows the closing panel, as requested
on 5 December 2026. Dark graphite and light paper variants match the profile;
empty days are flat tiles and actual daily counts control green column height.
The dynamic panel displays the source date range and updates independently
from the static exhibition. It contains no fabricated activity.
