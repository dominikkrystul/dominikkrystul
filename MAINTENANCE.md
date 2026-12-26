# Profile artwork

Original profile artwork for Dominik Krystul. The reference profile informed the README and scheduled SVG technique and the choice of three openly licensed font families. All scene composition, text, animation choreography and layout are original. Technology marks retain their recognizable brand colors, adjusted for legibility in light and dark themes. Sections use the Ink & Cobalt palette, open editorial compositions and transparent backgrounds where GitHub provides its own page surface. No reference profile artwork or rendering code was reused. The comparison font files are SIL OFL font subsets; their accompanying licenses are preserved in fonts/.

## Repository layout

- README.md: GitHub-flavored Markdown, picture sources for light/dark, desktop/mobile and reduced motion.
- assets/: generated, self-contained SVGs. No JavaScript, external images, or remote fonts.
- fonts/: Instrument Serif (regular and italic), Geist (regular and semibold), and Geist Mono. Font subsets from the reference profile, licensed under SIL OFL 1.1; the license texts are included.
- data/activity.json: exact daily public contribution counts and GitHub intensity levels for the last 365 days. The source and latest date are recorded in the file.
- scripts/fetch_activity.py: parses GitHub's public contribution calendar HTML using Python's standard library. If the markup, counts or dates are unexpected, the script fails instead of inventing or overwriting data.
- scripts/render.py: renders every SVG variant using the standard library. The hero engine projects a rotating 44-node network into original SVG/CSS artwork. A separate mobile continuation lets the two native Markdown links sit directly beneath the introduction; the desktop version keeps the artwork in the main hero. The conceptual transformer-inspired illustration uses token embeddings, causal attention and sequential processing, not a running model.
- scripts/technology_marks.json: embedded SVG path geometry for the nine technology marks. Geometry comes from Dominik's portfolio assets, Simple Icons (CC0) and Devicon (MIT, Python and Vue.js). The accompanying licenses are retained; trademark rights remain with their owners. The renderer is offline and does not request icons.
- scripts/organization_marks.json: self-contained marks sourced from the official HvA, HSLU and Shades websites. The HSLU source raster is used as an exact luminance mask for monochrome theme adaptation; Shades uses the two official PNG variants. HvA uses its official compact currentColor SVG paths. No external image requests are made.
- scripts/build_preview.py: rebuilds the README and writes a standalone local HTML preview beside the repository directory. The preview's JavaScript is local-only; the README never uses JavaScript.
- scripts/test_profile.py: validation of paths, data, and SVG structure.
- scripts/test_browser.py: optional browser regression test (Playwright + Pillow).
- .github/workflows/refresh.yml: scheduled refresh, manual dispatch, and refresh after script/workflow changes on main.

## Local review

From the repository root:

```sh
python3 scripts/fetch_activity.py
python3 scripts/render.py
python3 scripts/build_preview.py
python3 scripts/test_profile.py
```

Open the generated HTML file in a browser. It includes a color switch and pause control. For optional browser checks, install Playwright and Pillow in a virtual environment and install Chromium using Playwright's installer, then run `python3 scripts/test_browser.py`.

## Publishing (only after Dominik approves)

Create the public repository `dominikkrystul/dominikkrystul` with default branch `main` and commit the contents of this folder to its root. Do not copy the standalone HTML review file into the profile repository. GitHub displays the README on the profile when these conditions are met.

The workflow uses the built-in repository-scoped GITHUB_TOKEN only to commit and push changed generated assets; no personal token is required. The calendar is read from the public contribution page over HTTPS. If the public markup changes or GitHub rate-limits the request, the workflow fails and leaves the previous verified snapshot intact. GitHub schedules can be delayed; check the Actions tab for success. If writes are blocked by repository or organization settings, review Actions permissions and the branch rules rather than expanding credentials unnecessarily.

After publishing, manually dispatch Refresh profile artwork and verify the completed run and rendered page on GitHub in both themes. Browser media handling in GitHub's actual profile wrapper may differ from the standard picture element. The Markdown API accepted the markup during prepublication review, but actual profile rendering and GitHub-hosted workflow execution can only be confirmed after publishing.

## Content sources

- https://github.com/dominikkrystul/accord/blob/main/README.md and contracts/Accord.sol, docs/architecture.md, docs/business-rules.md (Accord approval path). The illustration shows the successful path; approval creates a provider claim, and the separate withdrawal transfers funds. The graphic is not a live transaction.
- https://github.com/dominikkrystul/portfolio/blob/main/README.md (portfolio)
- https://github.com/dominikkrystul/portfolio/blob/main/src/data/skills.ts (Python, Java, TypeScript, JavaScript, Vue.js, Node.js and Git; StemWijs and AI Tutor project evidence). Portfolio site URL is configured in src/utils/seo.ts and resolves to https://www.dominikkrystul.com/.
- https://github.com/dominikkrystul/accord/blob/main/frontend/package.json and https://github.com/dominikkrystul/accord/blob/main/package.json (React, TypeScript, Solidity, Node.js and JavaScript tooling).
- https://github.com/dominikkrystul/portfolio/tree/main/src/assets/icons/skills (six mark geometries), https://github.com/simple-icons/simple-icons/tree/develop/icons (React, Git, Solidity), https://github.com/devicons/devicon (Python and Vue.js).
- https://github.com/users/dominikkrystul/contributions (public contribution calendar)
- Education, focus and upcoming internship supplied by Dominik in previous conversations. The accepted role is AI & Automation Intern at Shades by Eric Kuster (Buildings Living B.V.), starting February 2027, in Amsterdam. The broad role involves AI tools and business process automation; the final assignment has not been confirmed. No proposed assignment or internal names are presented as completed work. The three Areas of Interest animations are conceptual illustrations, not claims about deployed systems.
- Reference font files: https://github.com/AVIVASHISHTA29/AVIVASHISHTA29/tree/main/fonts
- Font licenses: https://github.com/google/fonts/tree/main/ofl/instrumentserif ; https://github.com/google/fonts/tree/main/ofl/geist ; https://github.com/google/fonts/tree/main/ofl/geistmono
- Design review: public Taste Skill 2.6 guidance on visual hierarchy, plain language, original illustrations and responsive testing (https://github.com/Leonxlnx/taste-skill/tree/main/skills/taste-skill). Applied to the constrained SVG profile format, including its plain-language writing guide. Technology nodes move along bounded orbital arcs to keep their labels readable; independent SMIL packets complete full orbits. The interest artwork uses a distinct layered neural model, isometric processing modules and a layered application architecture. Static versions contain no SMIL or moving CSS. The heatmap and education timeline are intentionally static even in motion-enabled variants.

The profile does not expose private contact details, unverified metrics or employer information.

The LinkedIn link is sourced from the live portfolio website bundle. GitHub uses native Markdown links after the hero opening; the mobile artwork follows them.
