# Maintaining the profile exhibition

## Source of truth

Edit `profile.config.json` for identity, portfolio/social links, display order,
project descriptions, stacks, artwork identifiers and colors. The collections
must contain exactly four live products and five engineering projects. Live
products store only public deployment URLs. Public repository URLs belong only
to engineering projects.

`templates/readme.md` controls document structure. SVG wrapper templates are in
`templates/`; reusable vector artwork and layout functions are in
`scripts/generate_profile.py`. The generated README and 68 SVG variants are
checked into the repository so the profile requires no live backend, paid API,
network generation, custom secret or scheduled commit.

## Generate and validate

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/generate_profile.py
.venv/bin/python scripts/validate_assets.py
.venv/bin/python scripts/generate_profile.py --check
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/validate_links.py
```

Generation is deterministic. The `--check` option compares in memory and never
writes files. `--output /some/directory` builds a separate preview copy. No
current date, contribution data or token is used. When removing an asset,
remove only the corresponding obsolete generated variants; the validator
rejects orphaned variants. Font outlines are reproduced from the bundled OFL
fonts with pinned, project-local dependencies.

The link validator checks only public landing pages and public repository pages.
It makes at most two 15-second HTTPS requests per URL with four concurrent
requests. HTTP 404/410 fails; timeouts, 5xx, rate limits and login restrictions are
reported for contextual review. It does not label a sleeping backend as a
discontinued project and never calls authenticated or administration endpoints.

## Visual review without publishing

The optional Node dependencies are only for QA, not a frontend application.

```sh
npm ci --ignore-scripts
npx playwright install chromium
mkdir -p .local/qa
gh api markdown -f mode=gfm -f context=Alok-Yadav25/Alok-Yadav25 \
  -F text=@README.md > .local/qa/rendered-readme.html
npm run test:visual
```

`visual_qa.mjs` visits the existing public profile, inserts the GitHub API's
sanitized Markdown into the browser DOM, and substitutes local SVG responses.
It does not change the remote profile. It checks six viewport widths, both
browser color preferences, all card destinations, image loading, native heading
anchors, SVG text bounds, reduced motion, ambient motion and static fallback.

The script writes `.local/preview.html`, a standalone local review page with a
local snapshot of GitHub's styles. Open that file for a clickable preview. QA
reports and the full screenshot matrix stay under ignored `.local/qa`.
Selected before/after captures are in `docs/previews`.

The preview uses GitHub's real GFM sanitizer and production CSS, but local
asset substitution cannot prove final production raw-image delivery. Check the
published profile after an explicitly approved push.

## Automation

`.github/workflows/profile-build.yml` validates relevant changes and supports
manual dispatch. It has `contents: read`, performs no commit or push, and does
not require custom secrets. It checks configuration, generated output, SVGs,
privacy boundaries, regression tests and public links. There is no schedule and
no contribution tracking. The workflow has been prepared locally; it cannot be
run on GitHub until the user approves publication.

## Deployment-only sources

The four live-product cards must keep working if their source becomes private.
Do not add source URLs, raw artwork URLs, dynamic repository widgets or source
metadata to those cards. All approved public artwork lives in this repository.
The generator and validators enforce that boundary.

Changing repository visibility, migrating hosting, altering provider settings
and publishing this profile are separate actions requiring explicit approval.
Consult `docs/AUDIT.md` before changing Reversed's visibility.
