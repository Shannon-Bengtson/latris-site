# latris-site

The marketing and documentation site for **Latris**, served by GitHub Pages
at [latris.app](https://latris.app).

Plain HTML, one shared stylesheet and one small script. No framework and no
build step on deploy: what's committed is what's served.

## Pages

| Path | What it's for |
|---|---|
| `/` | Short landing page: hero (a drawing of the gallery's `river-cld` model, linked to its explorer), the live example (the library's `hernan-nhefs` explorer, embedded in an iframe), four pillars (the fourth, data you can check, links to `/data/`), the seven model families, "No rewrite between the expert and production" (`/#pipeline`: the model an expert built is the one a pipeline runs; links to `/deploy/`), who it's for, key facts |
| `/how-it-works/` | The workflow, data prepared in steps beside the model (`#data`, links to `/data/`), evidence on each claim, AI labelling, challenges, handover check, outputs (with the live explorer, `/examples/explorer/beach.html`, embedded in an iframe under "Made to be handed over"; narrow screens also get a button that opens it full page), history |
| `/formalisms/` | "Which model?": every model type by the question it answers (one table), then the seven families (systems, causal inference, evaluation, risk and safety, decisions, arguments, equations) with each type in depth, every model type (a generated list), uncertainty and sensitivity, what's available, what's on the roadmap. All hand-written except the generated list: when a type ships, add its row to the question table, a block under its family and its row in "What's available", and update the "fifteen" / "seven families" counts here, on the home page and on `/methods/`. Keep this URL: the library's README and `llms.txt` link to it |
| `/data/` | Preparing data (in the main nav, after Models): an AI writes each data step and the reader checks it by its output, checks and run record; steps and recipes (with a small inline diagram), seeing a step (`latris data view`), draft steps and AI-proposed steps (`#drafts`), checks and the read rule, tests of a step and a review that lapses when the step changes (`#review`), the four identities of the record, step templates, the store and its remote, binding an output to a factor and accepting it (`#binding`), the trace in the report (`#trace`), what a recorded step is not, and a command-line example run against a released latris (two steps, a binding and `latris data trace`). Hand-written; keep in step with the library's `docs/engineering/DATA.md` |
| `/ai/` | The connector for Claude and ChatGPT; agents driving the CLI; what data Latris receives |
| `/examples/` | The gallery of example models (rendered client-side from `/examples/gallery/gallery.json`), then a closer look at one library model (`hernan-nhefs`, quitting smoking and weight gain): what it says, its report embedded in an iframe, and what to click |
| `/examples/gallery/` | Generated: latris-examples' `build-gallery.yml` rebuilds every example model and commits the report, explorer and story pages here, plus `gallery.json`. Don't edit by hand; change the model in latris-examples |
| `/library/` | The model library (in the main nav): the textbook models latris ships (its replications), rendered client-side from `/library/models/library.json`, grouped and filterable by model type. Each card: source, how many of the original's results Latris reproduces, who has compared the expected values with the source, the checks table, the report and explorer, the `latris init --from` command and an "Open in the app" link (`app.latris.app/?library=<id>`). Before a latris release with the library, `library/models/` doesn't exist and the page says the library is being built |
| `/library/models/` | Generated: latris-examples' `build-gallery.yml` runs `tools/build_library.py` and commits each library model's report and explorer here, plus `library.json`. Don't edit by hand; the models live in latris (`src/latris/replications/`) |
| `/for-reviewers/` | For decision owners and reviewers: what they can check; what they can check about the data, the trace from a factor back to its datasets, review that lapses when a step changes, and what a record doesn't show (`#data`, links to `/data/`); review packs |
| `/deploy/` | Deploying a model (in the main nav): the rewrite problem, who does what (the model's author needs no code, the developer no domain knowledge), the four steps, the code, the three-part pin (version, milestone, latris version), what comes back with a result, how it fits git and CI, which model types. The story page; `/open-source/pipelines/` is the detail. Both describe `latris sync clone`, `version=`/`milestone=` pinning and the recorded latris version (released in latris 0.23.0); the snippets and their output were run against latris 0.25.1, and the review states are the library's (`checked`, `signed-off`): check them again when those change. |
| `/open-source/` | The open engine: library vs app, design, agents, quickstart |
| `/open-source/pipelines/` | Using a model from code: the contract, getting the project (`latris sync clone`), pinning by version, milestone and latris version, `latris predict` and `latris.load()`, pinning a version, `contract diff`. Hand-written; keep in step with the library's `docs/engineering/PREDICT.md` |
| `/formalisms/{mcda,ach,decision-tree,markov,argument-map,equation-model,theory-of-change,fault-tree,bow-tie,event-tree}/` | Generated by `tools/build.py --formalisms` from the installed `latris` (description, results in the report, each method with its use, limits and references). Every stable type without a hand-written page gets one; the Models page's "Every model type" list comes from the same run. Rerun after a latris release; replace a generated page with a hand-written one by removing its `@formalism` markers and adding its id to `HAND_WRITTEN` |
| `/formalisms/{cld,dag,bn,fcm,sd}/` | The scientific basis of each model type, for practitioners: what the arrows mean, lineage, known pitfalls and what Latris does about each, what's implemented, limits, references marked Implemented or Context. Hand-written; keep in step with `FOUNDATIONS.md` and the code |
| `/methods/` | "Scientific basis" hub: the citation rule, the evidence discipline, the ladder of causation, good practice, exclusions |
| `/methods/reference/` | Methods and foundations reference, generated from `docs/FOUNDATIONS.md` in the latris repo |
| `/examples/explorer/beach.html` | The live explorer embedded in How it works ("Made to be handed over"): a real Latris explorer page, self-contained. Built from `tools/explorer-example/beach.yaml` by `tools/explorer-example/build.py`, which needs the Latris app's `latris_present` installed. Rebuild after a release that changes the explorer. Not a stamped page: no markers, not in `PAGES`. The build script adds `noindex` (made-up numbers; it stays out of the sitemap) and rewrites the app template's em dashes |
| `/about/` | Founder, "Work with me", contact, release-notes sign-up |
| `/changelog/` | Every release of the open-source engine, generated from its git history |
| `/support/`, `/privacy/`, `/terms/` | Help and legal |
| `404.html` | Not found |

Old single-page anchors (`/#builders`, `/#about`, …) are redirected to their
new pages by `assets/site.js`. `/#example` still exists on the home page.

## Shared parts

- `assets/site.css`: every style. Brand tokens mirror `theme.ts` in the app.
- `assets/site.js`: sticky header, mobile menu, scroll reveal, copy buttons,
  the release-notes form (Formspree), and the legacy-anchor redirects. Pages
  work without it.
- The `<head>` boilerplate, site header and footer are stamped into every page
  by `tools/build.py`, between marker comments:

  ```html
  <!-- @head:start --> … <!-- @head:end -->
  <!-- @header:start --> … <!-- @header:end -->
  <!-- @footer:start --> … <!-- @footer:end -->
  ```

  Don't edit inside the markers by hand. To change the nav, footer or shared
  head, edit `tools/build.py` and run it. Also run it after changing
  `site.css` or `site.js`, so the cache-busting `?v=` hashes update. The hash is
  of the content with line endings read as LF, and pages are written with LF, so
  a Windows checkout stamps and writes what Linux does
  (`python3 tools/test_build.py` checks it; `check.yml` runs it).

```bash
python3 tools/build.py            # restamp every page
python3 tools/build.py --check    # exit 1 if any page is out of date

# Also regenerate /methods/ from the library repo (needs: pip install markdown)
python3 tools/build.py --foundations ../latris/docs/FOUNDATIONS.md   # writes /methods/reference/

# Also regenerate /changelog/ from the library's git history
# (needs a full clone with its tags: git -C ../latris fetch --unshallow --tags origin main)
python3 tools/build.py --changelog ../latris
python3 tools/build.py --llms ../latris/llms.txt   # the site's llms.txt, from the library's
python3 tools/build.py --formalisms   # model-type pages and list, from the installed latris
```

`python3 tools/build.py --facts` checks the hand-written pages against the
installed `latris` and each other: every internal link leads somewhere, every
`latris ...` in a `<code>` is a real command with real options, every "fifteen
model types" is the registry's number, the Models page has a question row and
a family block for every type, and "seven families" is the number of family
sections. `.github/workflows/check.yml` runs it, with `--check`, on every pull
request against the latest latris on PyPI; the release workflow runs it against
the new version, lists what it finds in its pull request, sets the
`latris-release / facts` status on it (failing while anything is found), and
starts `check.yml` on the release branch (a pull request a workflow opens starts
no other workflow by itself: GitHub makes a `pull_request` run of `check.yml` for
it and never starts it, and the release workflow deletes that run, so the pull
request shows only the runs that ran).

The changelog has one section per version (a `Bump version to X` commit, or a
`v*` tag with no bump commit), listing the commits that version has and no
earlier one had. Merges, style, CI and test commits, and commits that touch
only tests, CI or contributor notes are left out. A version with no `v*` tag
was never published (latris's Publish workflow makes the tag in the run that
publishes to PyPI) and is marked "Not published to PyPI". Run it after each
release, once the `v*` tag is pushed (the workflow below does this for you).

After a latris release, `.github/workflows/latris-release.yml` runs all of the
commands above against that version (`pip install latris==X`, and a full clone
of latris at tag `vX`) and opens a pull request on branch `latris-X`. That
pull request merges itself, and the Pages build is asked for, when `--facts`
found nothing and `check.yml` passes on the branch; otherwise, or when it is
labelled `hold` or someone added a commit to it, it waits for a person. How
it's started, run by hand and set up:
[latris's CLAUDE.md → "The four repos and a release"](https://github.com/Shannon-Bengtson/latris/blob/main/CLAUDE.md#the-four-repos-and-a-release).

A new page needs an entry in `PAGES` in `tools/build.py`, the three marker
pairs, a `<link rel="canonical">`, and a line in `sitemap.xml`.

## Other files

- `llms.txt`: the documentation map for AI agents. It's the latris repo's
  `llms.txt` with absolute links, plus the install line, the connector
  pointer, the website pages and the "Choosing a model type" guide. Keep the
  two in step: `tools/build.py --llms ../latris/llms.txt` rewrites it (links
  made absolute, the website section added, em dashes rewritten).
- `assets/og-image.png`: 1200×630 link-preview image.
- Worked examples are embedded live, not as screenshots: the home page and
  `/examples/` embed the library's `hernan-nhefs` explorer and report, and
  `/for-reviewers/` embeds the gallery's `river-cld` report (`.live-demo` and
  `.shot.live` in `site.css`). Those pages are rebuilt by latris-examples, so
  nothing here needs retaking when Latris changes. If either model is renamed
  or removed there, update the links and iframes on those three pages.
- `CNAME`, `robots.txt`, `sitemap.xml`, `favicon.svg`, `favicon.png`,
  `latris-wordmark.svg`.

## Public content check

`tools/check_public_content.py` scans a change for terms on a private list (server addresses,
names, figures) that a public repository must not carry; `.github/workflows/public-content.yml`
runs it on every pull request with the list from the `PUBLIC_CONTENT_DENYLIST` secret. Without
the list it passes and says so. See CLAUDE.md, "This repo is public".

## Open work

Open work for the site is its [GitHub issues](https://github.com/Shannon-Bengtson/latris-site/issues), not a list here.

## Deploy

GitHub Pages, deployed from `main` / root. The `CNAME` file sets the custom
domain on push. DNS: apex `A` records to GitHub Pages, `www` `CNAME` to
`shannon-bengtson.github.io`.

## Style

No em dashes in site copy. `/methods/reference/`, `/changelog/` and `llms.txt` are
generated from the latris repo, which does use them; `tools/build.py` rewrites them on
the way in (`EM_DASH_RULES` for the methods page), and `tools/explorer-example/build.py`
does the same for the explorer example. After `FOUNDATIONS.md` changes, read
the generated page and add a rule if a sentence reads badly.
