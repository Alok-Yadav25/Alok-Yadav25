# Verification and delivery

Final local verification: 5 December 2026.

The profile is implemented locally in `README.md`, with four live products and
five engineering projects. The user approved publication on 5 December 2026. The redesign is committed
and pushed to the profile repository. No product hosting or repository visibility
settings were changed.

## Results

- **19 automated tests passed**, with no failures.
- **11 public destinations returned HTTP 200**: portfolio, LinkedIn, four
  deployed products and five public engineering repositories.
- **12 browser layout cases passed** across six widths and both color schemes.
- All 17 displayed images loaded and all nine project cards retained their
  individual, correct destinations.
- All 68 generated SVG variants passed XML, identifier, reference, text-bound,
  description/technology spacing and accessibility metadata checks.
- Reduced motion disabled optional animation. Ambient animation was present;
  removing its CSS retained the complete static composition.
- Configuration, local asset paths, deterministic generation, source-link
  boundaries, credential-pattern scanning, core text contrast and asset budgets
  passed. `git diff --check` passed.

| Viewport | Actual GitHub content width | Dark | Light |
| --- | --- | --- | --- |
| 320 px | 238 px | Pass | Pass |
| 375 px | 293 px | Pass | Pass |
| 430 px | 348 px | Pass | Pass |
| 768 px | 398 px | Pass | Pass |
| 1024 px | 590 px | Pass | Pass |
| 1440 px | 846 px | Pass | Pass |

All cases had zero horizontal overflow. Cards naturally wrap into one column
where two cards do not fit. Compact compositions are selected independently of
the natural card wrapping. Visual inspection included desktop dark and phone
light previews, with targeted review of the engineering cards after increasing
copy size and separating descriptions from technology metadata.

## Performance

The full 68-variant SVG set is 805.8 KiB.
The default 17-image dark/desktop artwork selection is 202.8 KiB.
The two licensed build-time font files add approximately 76 KiB in the repository;
profile images do not load these fonts at runtime. Individual assets are below
the specified 80 KB card and 150 KB hero budgets. QA screenshots are separate
artifacts and are not loaded by the profile.

## Review artifacts

- [Interactive local preview](../.local/preview.html)
- [Before](previews/before-dark.png)
- [After: desktop dark](previews/after-desktop-dark.png)
- [After: desktop light](previews/after-desktop-light.png)
- [After: phone dark](previews/after-mobile-dark.png)
- [After: phone light](previews/after-mobile-light.png)
- [Machine-readable results](validation-results.json)
- [Design system](DESIGN_SYSTEM.md)
- [Maintenance instructions](MAINTENANCE.md)
- [Content and hosting audit](AUDIT.md)

The local interactive preview and detailed raw test outputs are deliberately
ignored by Git. Generate them with the documented visual-review command.

## Verification boundary

The browser harness uses GitHub's GFM sanitizer, production GitHub CSS and local
asset substitution. Native heading IDs are emulated for local navigation because
the Markdown API omits the heading permalinks added by GitHub's page renderer.
The source uses the standard generated anchors for its plain-English headings.
Live GitHub verification confirmed all 17 images, nine independently linked
project cards, desktop dark and mobile light variants, and zero horizontal
overflow. Section links target the actual `user-content-` heading IDs so native
browser navigation works without relying on optional GitHub scripts. The
read-only Actions workflow is validated on GitHub; see the publication record
in `validation-results.json`.

Browser preference can differ from a manually selected GitHub theme. Each SVG
has its own opaque surface and deliberate palette, preserving internal contrast.
Reversed's private-repository Pages eligibility remains unresolved; consult the
hosting audit before making its source private. No hosting migration is proposed
or performed as part of this profile implementation.

## Dynamic calendar update — 5 December 2026

The user requested a real 3D contribution calendar at the end and authorized
pushing it. This supersedes the original brief's removal of contribution
visuals. A dated GitHub snapshot now drives a light/dark isometric calendar.
The regular profile validation remains read-only; a separate explicitly
authorized daily workflow refreshes only the calendar snapshot and two SVGs.
Local regression coverage increases to 25 tests, including zero activity,
actual daily counts, duplicate dates and corrupt-total rejection. The panel
uses no source-repository metadata and exposes no credentials.

## ORBIT showcase replacement — 5 December 2026

At the user's request, ORBIT replaces Pulse in the fifth engineering position.
Four new responsive/theme SVGs show a globe and orbital paths. The description
and technology list come from the public ORBIT README and identify the project
as educational. No live-radar or operational collision-avoidance claim is made.
The retired Pulse card assets are removed. All 25 tests, 11 public links and
12 browser layout cases passed after the replacement. The dynamic contribution
calendar remains at the end.
