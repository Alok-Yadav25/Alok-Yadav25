# Content and deployment audit

Reviewed on 4 December 2026. This is a profile redesign, not a new verification
of every application feature or an instruction to change project hosting.

## Existing profile

Inspected the current README, original SVG/PNG assets, Python generator,
maintenance notes and daily contribution workflow. The local checkout was
fast-forwarded to the existing remote state before editing; its additions to
the old contribution table were reviewed. The new brief explicitly removes
that table, status statements, old project cards and all contribution visuals.
Only files belonging to that previous profile design are removed. The old
write-enabled daily workflow is replaced by a read-only validation workflow.
No unrelated project is modified.

## Project evidence

Repository READMEs, dependency declarations and the existing portfolio were
reviewed. The four product public landing pages were also loaded in Chromium.
No owner token was entered, no private dashboard was inspected and no live
simulation, model promotion or workflow execution was started.

| Product | Public evidence and content boundary |
| --- | --- |
| CODEATLAS | Public landing and account-based code-intelligence workflow; claims describe source-linked architecture, graphs and evidence-grounded insight. |
| AUTOMATA | Public landing; hosted execution uses owner sign-in. Optional hosted Groq inference is disabled in the reviewed documentation. No unrestricted execution is promised. |
| GENESIS | Public landing; hosted simulation controls require the owner token. Optional hosted Groq inference is disabled. The card describes a simulation platform, not conscious agents or predictions of real societies. |
| Reversed | Public landing and browser sandbox; private live Groq runs need owner authentication. The card describes recording, branching and comparison, without promising public private-run access. |

Public engineering repositories were confirmed for REVIVA, DevPilot, VEIL,
NEXUS and ORBIT. Their copy is based on their documented implementation.
REVIVA's curves in the profile are expressly illustrative, not measured model
improvement. DevPilot describes patches for human review, not general repair
success. ORBIT is an educational orbital-mechanics workstation: propagated
positions are model estimates, and the public demo begins with labeled fixture
objects. Its card does not imply live radar data or operational collision
avoidance. The public ORBIT README was reviewed for this replacement.

The toolkit is supported by the reviewed project material and portfolio:
Python/PyTorch/computer vision in the portfolio and earlier ML projects;
XGBoost, MLflow, DVC and Evidently in REVIVA; LangGraph/Groq in agent projects;
Redis, Neo4j and Qdrant in NEXUS; Spring Boot in NEXUS/VEIL; React, Next.js,
TypeScript, Tailwind, Motion and Three.js across the reviewed interfaces;
Docker, GitHub Actions and automated tests in the project build systems.
These are tools used, not proficiency percentages or years of experience.

## Public link checks

The portfolio, LinkedIn, all four product deployments and all five engineering
repository pages returned HTTP 200 in the bounded public link check. This
establishes page reachability at review time, not API uptime or unrestricted
access to authenticated features. Detailed local results are in
`.local/qa/link-report.json` and `.local/qa/deployment-audit.json`.

## Private-source hosting

The profile contains no source link for its four deployed-only products. Their
artwork is self-contained in this profile repository and will not disappear
when product source becomes private.

Vercel supports Git-based deployment subject to repository and account access.
The documented Hobby restriction concerns private repositories owned by GitHub
organizations; ownership and commit-author requirements still apply. Private
repository access must remain authorized to the Vercel GitHub integration.
See [Vercel Git deployment](https://vercel.com/docs/git) and
[project collaboration requirements](https://vercel.com/docs/deployments/troubleshoot-project-collaboration).
This review did not change or test provider integration permissions after a
visibility change.

Render also needs an authorized connected Git provider for private source.
A service using an anonymous public Git URL may lose build access after a
visibility change. Review the connected GitHub app and repository selection
first. See [Render Git provider access](https://render.com/docs/git-provider).
No service settings, deployment URLs or provider permissions were changed.

### Reversed: unresolved prerequisite before privacy

The read-only GitHub Pages API confirms a public project site, deployed through
a workflow from `main`, at its existing supplied URL. The authenticated user
API did not expose a plan value in this session, so private-source Pages
eligibility could not be established.

[GitHub's Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
states that private-repository Pages requires an eligible paid plan. Keep the
existing hosting and repository visibility until eligibility is confirmed. If
that plan is unavailable, a separately approved migration is needed before
making the source private. No replacement URL is guessed and no migration or
visibility change is performed by this redesign.

## Rendering limits

Browser color preference and the user's manually selected GitHub theme can
mismatch. Each card has an opaque, intentional surface, so this does not
invalidate its text contrast. There is no supported way for an embedded SVG to
read GitHub's account theme selection.

Testing uses GitHub's sanitized GFM API output, production GitHub CSS and local
SVG response substitution. Publication was explicitly approved on 5 December 2026. The files are now
committed and pushed. Live image delivery, responsive source selection and
section navigation were checked on GitHub. The validation workflow runs with
read-only repository permissions. See `QA_REPORT.md` for final results.
