#!/usr/bin/env python3
"""Stamp the shared head, header and footer into every page of latris.app.

The site is plain HTML served by GitHub Pages with no build step on deploy.
This script is run by hand after editing a partial below, and its output is
committed. Each page carries marker comments; everything between a pair of
markers is owned by this script and overwritten on every run:

    <!-- @head:start -->     ... <!-- @head:end -->      shared <head> lines
    <!-- @header:start -->   ... <!-- @header:end -->    skip link + site header
    <!-- @footer:start -->   ... <!-- @footer:end -->    site footer

It can also regenerate the Changelog page from the library's git history
(one section per version; needs a full, unshallow clone with its `v*` tags,
which say which versions were published to PyPI):

    python3 tools/build.py --changelog ../latris

    <!-- @changelog:start --> ... <!-- @changelog:end -->

and the Methods page body from the library's methods reference (needs
`pip install markdown`; em dashes are rewritten, see EM_DASH_RULES).
`--llms ../latris/llms.txt` rewrites the site's llms.txt from the repo's.

    python3 tools/build.py --foundations ../latris/docs/FOUNDATIONS.md

    <!-- @foundations:start --> ... <!-- @foundations:end -->

`--formalisms` generates, from the installed `latris` (its capability and
surface manifests and its methods registry), a page for every stable model
type that has no hand-written one (`formalisms/<type>/`, everything between
`@formalism` markers), the "Every model type" list on the Models page
(`@formalisms` markers) and their sitemap entries. Hand-written pages keep
their prose; the list of types and what each runs can't drift from the
library. Needs `pip install latris` (or `-e ../latris`).

    python3 tools/build.py --formalisms

`--replications` runs the library's replications (`latris replicate check`:
textbook models rebuilt in Latris, checked against their known results) and
writes what each expected and what Latris computed to `/methods/replications/`.
Needs the installed `latris` and a git identity (the builds commit).

    python3 tools/build.py --replications

    <!-- @replications:start --> ... <!-- @replications:end -->

`--check` exits 1 if any page is out of date (useful in CI).
Standard library only, except `markdown` for --foundations.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent

# Pages that get the shared chrome, by URL path -> file.
PAGES = {
    "/": "index.html",
    "/how-it-works/": "how-it-works/index.html",
    "/formalisms/": "formalisms/index.html",
    "/ai/": "ai/index.html",
    "/examples/": "examples/index.html",
    "/for-reviewers/": "for-reviewers/index.html",
    "/open-source/": "open-source/index.html",
    "/open-source/pipelines/": "open-source/pipelines/index.html",
    "/methods/": "methods/index.html",
    "/methods/reference/": "methods/reference/index.html",
    "/methods/replications/": "methods/replications/index.html",
    "/formalisms/cld/": "formalisms/cld/index.html",
    "/formalisms/dag/": "formalisms/dag/index.html",
    "/formalisms/bn/": "formalisms/bn/index.html",
    "/formalisms/fcm/": "formalisms/fcm/index.html",
    "/formalisms/sd/": "formalisms/sd/index.html",
    "/about/": "about/index.html",
    "/changelog/": "changelog/index.html",
    "/support/": "support/index.html",
    "/privacy/": "privacy/index.html",
    "/terms/": "terms/index.html",
    "/404": "404.html",
}

# Main navigation: (label, href). "Open Latris" is added as the button.
NAV = [
    ("How it works", "/how-it-works/"),
    ("Models", "/formalisms/"),
    ("Science", "/methods/"),
    ("Use with AI", "/ai/"),
    ("Examples", "/examples/"),
    ("Open source", "/open-source/"),
    ("About", "/about/"),
]

FOOTER_COLS = [
    ("Product", [
        ("How it works", "/how-it-works/"),
        ("Which model?", "/formalisms/"),
        ("Scientific basis", "/methods/"),
        ("Examples", "/examples/"),
        ("For reviewers", "/for-reviewers/"),
        ("Use with AI", "/ai/"),
        ("Open Latris", "https://app.latris.app/"),
    ]),
    ("Open source", [
        ("Library and CLI", "/open-source/"),
        ("Use in a pipeline", "/open-source/pipelines/"),
        ("Methods reference", "/methods/reference/"),
        ("Changelog", "/changelog/"),
        ("GitHub", "https://github.com/Shannon-Bengtson/latris"),
        ("PyPI", "https://pypi.org/project/latris/"),
        ("llms.txt", "/llms.txt"),
    ]),
    ("Latris", [
        ("About", "/about/"),
        ("Contact", "/about/#contact"),
        ("Support", "/support/"),
        ("Privacy", "/privacy/"),
        ("Terms", "/terms/"),
    ]),
]


def asset_version(rel: str) -> str:
    return hashlib.sha256((SITE / rel).read_bytes()).hexdigest()[:10]


def head_html() -> str:
    css_v = asset_version("assets/site.css")
    js_v = asset_version("assets/site.js")
    return f"""
  <script>document.documentElement.classList.add('js')</script>
  <!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "f91a76ef1e8144e9bbbbe3bd2412cd1a"}}'></script><!-- End Cloudflare Web Analytics -->
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <link rel="alternate icon" href="/favicon.png" />
  <meta name="theme-color" content="#f4f1eb" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700&family=DM+Sans:wght@400;500;600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/site.css?v={css_v}" />
  <script src="/assets/site.js?v={js_v}" defer></script>
  """


def _link(label: str, href: str, current: str) -> str:
    here = ' aria-current="page"' if href == current else ""
    return f'<a href="{href}"{here}>{label}</a>'


def _nav_link(label: str, href: str, current: str) -> str:
    # A section's pages (e.g. /formalisms/cld/) mark their section as current.
    here = ' aria-current="page"' if current == href or (href != "/" and current.startswith(href)) else ""
    return f'<a href="{href}"{here}>{label}</a>'


def header_html(current: str) -> str:
    links = "\n        ".join(_nav_link(l, h, current) for l, h in NAV)
    return f"""
  <a class="skip" href="#main">Skip to content</a>
  <header class="site">
    <div class="wrap header-inner">
      <a class="brand" href="/" aria-label="Latris home">
        <img src="/latris-wordmark.svg" alt="Latris" width="85" height="26" />
      </a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
        Menu
      </button>
      <nav class="nav" id="site-nav" aria-label="Main">
        {links}
        <a class="btn-nav" href="https://app.latris.app/">Open Latris</a>
      </nav>
    </div>
  </header>
  """


def footer_html(current: str) -> str:
    cols = []
    for title, links in FOOTER_COLS:
        items = "\n            ".join(f"<li>{_link(l, h, current)}</li>" for l, h in links)
        cols.append(f"""
        <div>
          <h2>{title}</h2>
          <ul>
            {items}
          </ul>
        </div>""")
    return f"""
  <footer class="site">
    <div class="wrap foot-grid">
      <div class="foot-brand">
        <img src="/latris-wordmark.svg" alt="Latris" width="72" height="22" />
        <p>Models that show their evidence.</p>
        <p>© 2026 Latris · Made in Australia</p>
      </div>{"".join(cols)}
    </div>
  </footer>
  """


def replace_block(text: str, name: str, body: str, path: str) -> str:
    pat = re.compile(rf"(<!-- @{name}:start -->)(.*?)(<!-- @{name}:end -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"{path}: missing <!-- @{name}:start/end --> markers")
    return pat.sub(lambda m: m.group(1) + body + m.group(3), text, count=1)


# ── Methods page from FOUNDATIONS.md ─────────────────────────────────────

GITHUB_DOCS = "https://github.com/Shannon-Bengtson/latris/blob/main/docs/"


# The site's copy uses no em dashes. FOUNDATIONS.md does, so they are rewritten
# on the way in: specific patterns first (pairs become parentheses or a colon,
# clause joins a semicolon), then any other em dash becomes a comma. Read the
# generated page after FOUNDATIONS.md changes; add a rule here if one reads badly.
_W = r"\s+"  # the source wraps lines anywhere
EM_DASH_RULES = [
    # Paired asides
    (r"The guide by question\s+—\s+([\s\S]*?\(SD\))\s+—\s+lives at", r"The guide by question, \1, lives at"),
    (r"Matter method\s+—\s+(Schoenberg, Davidsen[\s\S]*?Review\*)\s+—\s+with", r"Matter method (\1), with"),
    (r"vocabulary\s+—\s+(claims, warrants, rebuttals)\s+—\s+is", r"vocabulary (\1) is"),
    (r"test\s+—\s+(`latris capabilities`, `excluded_by_design`)\)", r"test: \1)"),
    # Headings, bold labels and table cells take a colon
    (r"^(#+ [^\n]*?)\s+—\s+", r"\1: "),
    (r"\*\*Limits\s+—\s+", "**Limits: "),
    (r"(\| [^|\n]*?)\s+—\s+", r"\1: "),
    (r"graph surgery\s+—\s+", "graph surgery: "),
    # Two clauses joined: a semicolon
    (r"\s+—\s+(?=it" + _W + r"implements|they" + _W + r"are|weights" + _W + r"need|no" + _W + r"junction"
     r"|see" + _W + r"`latris|the" + _W + r"method" + _W + r"explains|a" + _W + r"paraphrase|a" + _W + r"check)",
     "; "),
]


def strip_em_dashes(md: str) -> str:
    for pat, rep in EM_DASH_RULES:
        md = re.sub(pat, rep, md, flags=re.M)
    md = re.sub(r"\n(\s*)—\s+", r",\n\1", md)    # a dash that starts a wrapped line
    md = re.sub(r"\s+—\s+", ", ", md)            # anything else
    return md.replace("—", ", ")


def foundations_html(md_path: Path) -> str:
    try:
        import markdown  # type: ignore
    except ImportError:
        raise SystemExit("--foundations needs the markdown package: pip install markdown")
    src = md_path.read_text(encoding="utf-8")
    src = re.sub(r"\A# .*\n", "", src)  # the page supplies its own <h1>
    src = strip_em_dashes(src)
    html = markdown.markdown(src, extensions=["tables", "sane_lists"])

    def fix(m: re.Match) -> str:
        href = m.group(1)
        if href.startswith("https://latris.app/"):
            href = href[len("https://latris.app"):]
        elif href == "../llms.txt":
            href = "/llms.txt"
        elif not re.match(r"^(https?:|mailto:|#|/)", href):
            href = GITHUB_DOCS + href
        return f'href="{href}"'

    html = re.sub(r'href="([^"]+)"', fix, html)
    html = html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return f"\n<!-- Generated from docs/FOUNDATIONS.md in the latris repo by tools/build.py. Don't edit by hand. -->\n{html}\n"


# ── Changelog page from the library's git history ────────────────────────

# Commit kinds that say nothing to a reader of the site: style, CI, test and
# chore commits by their prefix, version bumps, and merges (also left out by
# `--no-merges`; the pattern catches a merge subject on an ordinary commit).
_SKIP = re.compile(
    r"^(style|ci|test|tests|chore|build)(\(|:|!)|^Bump version|\btest:"
    r"|^Merge (pull request|remote-tracking branch|branch|main\b)|^Merge .* into \S+$", re.I)
# A commit that only touches these changes nothing a user of the library gets
# (tests, CI, the notes for contributors and coding agents, and the design and
# planning docs under docs/), whatever its subject. The changelog lists what
# shipped in the package; plans and notes stay off it.
_INTERNAL_PATH = re.compile(r"^(tests/|\.github/|docs/|(.*/)?(CLAUDE|AGENTS)\.md$)")
_PREFIX = re.compile(r"^[a-z]+(\(([^)]+)\))?!?:\s*")
_MONTHS = ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"]


def _human_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{int(d)} {_MONTHS[int(m) - 1]} {y}"


def _commit_html(subject: str) -> str:
    import html as _html
    m = _PREFIX.match(subject)
    if m:
        scope = m.group(2)
        subject = subject[m.end():]
        if scope:
            subject = f"{scope.capitalize()}: {subject}"
    if not subject.startswith("latris "):  # keep command names as typed
        subject = subject[:1].upper() + subject[1:]
    subject = re.sub(r"\s+—\s+", ", ", subject).replace("—", ", ")
    text = _html.escape(subject, quote=False)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", text)


def changelog_html(repo: Path) -> str:
    import subprocess

    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout

    ref = "origin/main"
    if subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "-q", ref],
                      capture_output=True).returncode != 0:
        ref = "HEAD"
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise SystemExit(f"{repo} is a shallow clone; run `git -C {repo} fetch --unshallow --tags origin main` first")

    # Pushing a `v*` tag is what publishes a release to PyPI, so the tags say
    # which versions were published. A version that was bumped but never tagged
    # is marked; its changes ship in the next published version.
    tagged: dict[str, str] = {}  # commit sha -> version
    for line in git("for-each-ref", "refs/tags/v*", "--format=%(objectname) %(*objectname) %(refname:short)").splitlines():
        *shas, tag = line.split()
        tagged[shas[-1]] = tag[1:]  # an annotated tag's commit is the second sha
    if not tagged:
        raise SystemExit(f"{repo} has no v* tags, so there's no telling which versions were published; "
                         f"run `git -C {repo} fetch --tags origin` first")
    published = set(tagged.values())

    # A release is a "Bump version to X" commit, the first commit, or a tagged
    # commit. Two in a row with the same version (0.13.0 was bumped twice) are one.
    releases: list[tuple[str, str, str]] = []  # (version, date, sha), oldest first
    for line in git("log", ref, "--reverse", "--date=short", "--format=%H%x1f%cd%x1f%s").splitlines():
        sha, date, subject = line.split("\x1f", 2)
        m = re.match(r"Bump version to (\S+)", subject) or re.match(r"Initial commit\b.*?(\d+\.\d+\.\d+)", subject)
        version = m.group(1) if m else tagged.get(sha)
        if not version:
            continue
        if releases and releases[-1][0] == version:
            releases.pop()
        releases.append((version, date, sha))

    def subjects(tip: str, earlier: list[str]) -> list[str]:
        """What `tip` has that no earlier release had, newest first: by ancestry, so a
        branch merged after a release is listed under the release it first shipped in."""
        log = git("log", "--no-merges", "--format=%x1e%s%x1f", "--name-only", tip, "--not", *earlier)
        out: list[str] = []
        for record in log.split("\x1e")[1:]:
            subject, files = record.split("\x1f", 1)
            paths = files.split()
            subject = re.sub(r"\s*\(#\d+\)$", "", subject.strip())  # a squash merge's PR number
            if _SKIP.search(subject) or (paths and all(_INTERNAL_PATH.match(f) for f in paths)):
                continue
            if subject.startswith("Initial commit"):
                subject = "First open-source release"
            if subject not in out:
                out.append(subject)
        return out

    out = ["\n<!-- Generated from the latris repo's git history by tools/build.py --changelog. Don't edit by hand. -->"]
    # Oldest first, so a change that was cherry-picked onto a later branch is
    # listed once, under the release it first shipped in.
    seen: set[str] = set()
    per_release: list[list[str]] = []
    for i in range(len(releases) + 1):
        tip = releases[i][2] if i < len(releases) else ref
        items = [s for s in subjects(tip, [r[2] for r in releases[:i]]) if s not in seen]
        seen.update(items)
        per_release.append(items)
    pending = per_release.pop()
    if pending:
        out.append('<h2 id="unreleased">Unreleased</h2>\n<ul>')
        out += [f"  <li>{_commit_html(s)}</li>" for s in pending]
        out.append("</ul>")
    for i in range(len(releases) - 1, -1, -1):
        version, date, sha = releases[i]
        items = per_release[i]
        note = "" if version in published else ' <span class="status-pill later">Not published to PyPI</span>'
        out.append(f'<h2 id="v{version}"><a href="https://github.com/Shannon-Bengtson/latris/commit/{sha}">{version}</a> '
                   f'<span class="status-pill">{_human_date(date)}</span>{note}</h2>')
        if items:
            out.append("<ul>")
            out += [f"  <li>{_commit_html(s)}</li>" for s in items]
            out.append("</ul>")
        else:
            out.append("<p>Fixes and maintenance.</p>")
    return "\n".join(out) + "\n"


# ── llms.txt from the library's copy ────────────────────────────────────

WEBSITE_SECTION = """## Website (for the person you're helping)

- [How it works](https://latris.app/how-it-works/): the workflow, evidence on each claim, AI-proposed labelling, challenges, outputs.
- [Which model?](https://latris.app/formalisms/): fifteen model types in seven families (systems, causal inference, evaluation, risk and safety, decisions, arguments, equations), chosen by the question each answers; what's available and what's on the roadmap.
- [Use with AI](https://latris.app/ai/): the connector for Claude and ChatGPT, and agents driving the CLI.
- [For reviewers](https://latris.app/for-reviewers/): what a decision owner or reviewer can check; review packs.
- [Example](https://latris.app/examples/): the river-health model and its live report.
- [Scientific basis](https://latris.app/methods/): the citation rule, the evidence discipline, the ladder of causation, and links to each model type's page.
- Per model type, for practitioners (what the arrows mean, lineage, known pitfalls and what Latris does about each, limits, references marked implemented or context): [CLD](https://latris.app/formalisms/cld/), [DAG](https://latris.app/formalisms/dag/), [BN](https://latris.app/formalisms/bn/), [FCM](https://latris.app/formalisms/fcm/), [SD](https://latris.app/formalisms/sd/). Every other model type has a page generated from the library (methods, limits, references), linked from [Which model?](https://latris.app/formalisms/#every), e.g. [equation models](https://latris.app/formalisms/equation-model/).
- [Use a model in a pipeline](https://latris.app/open-source/pipelines/): a model's contract (inputs and outputs), `latris predict` and `latris.load()` on a pinned version, and checking whether a newer version breaks a caller.
- [Methods reference](https://latris.app/methods/reference/): mirrored from docs/FOUNDATIONS.md.
- [Changelog](https://latris.app/changelog/): every release, from the git history.

"""


# ── model types, from the installed library ──────────────────────────

HAND_WRITTEN = {"cld", "dag", "bn", "fcm", "sd"}  # formalisms/<id>/ pages written by hand


def _latris_json(*args: str):
    import json
    import subprocess

    out = subprocess.run([sys.executable, "-m", "latris", *args], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def latris_types() -> list[dict]:
    """Every stable model type: id, names, description, results, and the methods behind it."""
    caps = {t["id"]: t for t in _latris_json("capabilities", "--json")["model_types"]}
    surface = _latris_json("capabilities", "--surface")["model_types"]
    foundations = _latris_json("foundations", "--json")
    out = []
    for t in surface:
        c = caps[t["id"]]
        out.append({
            **t, "description": c["description"], "short_name": c["short_name"],
            "methods": [f for f in foundations if t["id"] in f["applies_to"]],
            "slug": t["id"].replace("_", "-"),
        })
    return out


def _esc(s: str) -> str:
    """Escaped, with the site's no-em-dash rule applied to text that comes from the library."""
    import html

    s = re.sub(r"\s*—\s*", ", ", s)
    return html.escape(s, quote=True)


def _md_inline(s: str) -> str:
    """*Title* → <em>Title</em>, `code` → <code>code</code>, on escaped text."""
    s = _esc(s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def type_href(t: dict) -> str:
    return f"/formalisms/{t['id'] if t['id'] in HAND_WRITTEN else t['slug']}/"


def latris_replications() -> tuple[str, list[dict]]:
    """(the installed latris's version, every replication's check report). A replication that fails is
    shown as failing, never left out."""
    import json
    import subprocess

    version = subprocess.run([sys.executable, "-m", "latris", "--version"], capture_output=True, text=True,
                             check=True).stdout.strip().split()[-1]
    out = subprocess.run([sys.executable, "-m", "latris", "--json", "replicate", "check"],
                         capture_output=True, text=True)
    if out.returncode not in (0, 1):
        raise SystemExit(f"latris replicate check failed: {out.stderr or out.stdout}")
    return version, json.loads(out.stdout)["result"]


BASIS = {
    "published": "Published",
    "closed_form": "Closed form",
    "exact": "Exact",
}


def _rep_value(v) -> str:
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return f"{v:,.0f}" if abs(v) >= 10_000 else f"{v:.6g}"
    if isinstance(v, list):
        return "; ".join("{" + ", ".join(s) + "}" for s in v)
    return str(v)


def replications_html(version: str, reports: list[dict]) -> str:
    passed = sum(r["passed"] for r in reports)
    parts = [f"""
        <p>Latris {_esc(version)}: <strong>{passed} of {len(reports)}</strong> replications
          reproduce every expected result.</p>"""]
    for r in reports:
        rows = "\n".join(
            f'            <tr><th scope="row">{_esc(o["claim"])}</th>'
            f'<td>{_esc(_rep_value(o["expected"]))}</td>'
            f'<td>{_esc(_rep_value(o["actual"]))}</td>'
            f'<td>{BASIS.get(o["basis"], _esc(o["basis"]))}</td>'
            f'<td>{"Reproduced" if o["passed"] else "<strong>Differs</strong>"}</td></tr>'
            for o in r["outcomes"]
        )
        wheres = "\n".join(
            f"            <li><strong>{_esc(o['claim'])}:</strong> {_esc(o['where'])}</li>" for o in r["outcomes"]
        )
        who = {"person": "a person", "ai": "an AI", "no": "nobody yet"}
        counts = [f"{n} by {who[w]}" for w in ("person", "ai", "no")
                  if (n := sum(o.get("checked") == w for o in r["outcomes"]))]
        compared = ", ".join(counts)
        status = "on" if r["passed"] else "later"
        label = "Reproduced" if r["passed"] else "Differs"
        parts.append(f"""
        <h2 id="{_esc(r['id'])}">{_esc(r['title'])} <span class="status-pill {status}">{label}</span></h2>
        <p class="meta">{_esc(r['model_type'].upper())} · {_esc(r['source'])}</p>
        <div class="table-wrap">
          <table class="glance">
            <tr><th scope="col">Check</th><th scope="col">Expected</th><th scope="col">Latris</th>
              <th scope="col">Basis</th><th scope="col"></th></tr>
{rows}
          </table>
        </div>
        <details>
          <summary>Where each expected value comes from</summary>
          <ul>
{wheres}
          </ul>
        </details>
        <p class="meta">Expected values compared with the original: {compared}.</p>
        <p class="meta">Rerun it: <code>latris replicate check {_esc(r['id'])}</code>, or
          <code>latris replicate build {_esc(r['id'])} my-copy</code> for the model itself.</p>""")
    return "\n".join(parts) + "\n        "


def formalisms_list_html(types: list[dict]) -> str:
    rows = "\n".join(
        f'          <tr><th scope="row"><a href="{type_href(t)}">{_esc(t["display_name"])}</a></th>'
        f"<td>{_esc(t['description'])}</td></tr>"
        for t in types
    )
    return f"""
        <h2 id="every">Every model type</h2>
        <p>The full list, from the library itself. Each links to what it claims, the methods behind it,
          their references and their limits.</p>
        <div class="table-wrap">
          <table class="glance">
{rows}
          </table>
        </div>
        """


def formalism_page_body(t: dict) -> str:
    results = "".join(f"<li>{_esc(r['title'])}</li>" for r in t["results"])
    methods = "".join(
        f'<h3>{_esc(m["method"])}</h3>\n'
        f"<p><strong>Used for:</strong> {_md_inline(m['used_for'])}.</p>\n"
        + (f"<p><strong>Limits:</strong> {_md_inline(m['limits'])}</p>\n" if m.get("limits") else "")
        + f"<p class=\"refs\"><strong>References:</strong> {_md_inline(m['citation'])}</p>\n"
        for m in t["methods"]
    )
    cli = f"<code>latris {_esc(t['cli'])}</code>" if t.get("cli") else ""
    return f"""
    <section class="page-hero">
      <div class="wrap">
        <p class="crumb"><a href="/methods/">Scientific basis</a> › <a href="/formalisms/">Model types</a></p>
        <p class="eyebrow">{_esc(t["display_name"])}</p>
        <h1>{_esc(t["display_name"])}</h1>
        <p class="lead">{_esc(t["description"])}</p>
      </div>
    </section>

    <div class="wrap">
      <article class="prose-card prose">
        <h2 id="glance" style="margin-top:0">At a glance</h2>
        <table class="glance">
          <tr><th scope="row">In Latris</th><td>Built on the same factors, links and evidence as every other model
            type{(", with " + cli) if cli else ""}, in chat (the Latris connector) or in a share link.</td></tr>
          <tr><th scope="row">Results in the report</th><td><ul>{results}</ul></td></tr>
        </table>

        <h2 id="methods">The methods, their references and their limits</h2>
        {methods}
        <p>Every number carries where it came from, and a value nobody has verified is flagged where the result
          rests on it. Every method Latris implements is in the <a href="/methods/reference/">methods reference</a>.</p>
      </article>
    </div>
    """


def _plural(display_name: str) -> str:
    """'Equation Model' → 'equation models'; 'Fault Tree' → 'fault tree models'."""
    name = display_name.lower()
    return f"{name}s" if name.endswith("model") else f"{name} models"


def formalism_page_shell(t: dict) -> str:
    url = f"https://latris.app/formalisms/{t['slug']}/"
    title = f"{t['display_name']} in Latris: methods and limits"
    desc = f"How Latris builds and analyses {_plural(t['display_name'])}: the methods, references and limits."
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{_esc(title)}</title>
  <meta name="description" content="{_esc(desc)}" />
  <link rel="canonical" href="{url}" />
  <meta property="og:site_name" content="Latris" />
  <meta property="og:title" content="{_esc(t['display_name'])}: the scientific basis" />
  <meta property="og:description" content="{_esc(desc)}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="https://latris.app/assets/og-image.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <!-- @head:start -->
  <!-- @head:end -->
</head>
<body>
  <!-- @header:start -->
  <!-- @header:end -->

  <main id="main">
  <!-- @formalism:start -->
  <!-- @formalism:end -->
  </main>

  <!-- @footer:start -->
  <!-- @footer:end -->
</body>
</html>
"""


def sitemap_with(urls: list[str], text: str, lastmod: str) -> str:
    missing = [u for u in urls if f"<loc>{u}</loc>" not in text]
    entries = "".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{lastmod}</lastmod>\n    <changefreq>monthly</changefreq>\n"
        f"    <priority>0.6</priority>\n  </url>\n" for u in missing
    )
    return text.replace("</urlset>", entries + "</urlset>") if missing else text


def _llms_dashes(s: str) -> str:
    """The site's no-em-dash rule for llms.txt: a dash after a list item's label or link
    (`- **Label** — text`, `- [Doc](url) — text`) becomes a colon, any other a comma."""
    s = re.sub(r"^(\s*[-*] (?:\*\*[^*\n]+\*\*|`[^`\n]+`|\[[^\]\n]+\]\([^)\n]+\)))[ \t]+—[ \t]+", r"\1: ", s, flags=re.M)
    s = re.sub(r"\n([ \t]*)—[ \t]+", r",\n\1", s)  # a dash that starts a wrapped line
    s = re.sub(r"[ \t]+—\s*\n", ",\n", s)            # or ends one
    s = re.sub(r"[ \t]*—[ \t]*", ", ", s)
    return s


def llms_txt(repo_llms: Path) -> str:
    """The repo's llms.txt with absolute links, pointing humans at the site,
    plus the website pages. Everything else is maintained in the latris repo."""
    s = _llms_dashes(repo_llms.read_text(encoding="utf-8"))
    s = re.sub(r"\]\((?!https?:|#)([^)]+)\)", lambda m: f"]({GITHUB_DOCS[:-5]}{m.group(1)})", s)
    s = s.replace("humans start at README.md.", "humans start at https://latris.app.", 1)
    if "## Engineering docs" not in s:
        raise SystemExit(f"{repo_llms}: no '## Engineering docs' heading to put the website section before")
    return s.replace("## Engineering docs", WEBSITE_SECTION + "## Engineering docs", 1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if any page would change")
    ap.add_argument("--foundations", type=Path, help="path to latris/docs/FOUNDATIONS.md")
    ap.add_argument("--changelog", type=Path, help="path to a full (unshallow) clone of the latris repo")
    ap.add_argument("--llms", type=Path, help="path to latris/llms.txt; writes the site's llms.txt from it")
    ap.add_argument("--replications", action="store_true",
                    help="run the installed latris's replications and write /methods/replications/")
    ap.add_argument("--formalisms", action="store_true",
                    help="generate model-type pages and the Models list from the installed latris")
    args = ap.parse_args()

    stale = []
    replications = latris_replications() if args.replications else None
    types = latris_types() if args.formalisms else []
    generated = {f"/formalisms/{t['slug']}/": t for t in types if t["id"] not in HAND_WRITTEN}
    for url, t in generated.items():
        path = SITE / url.strip("/") / "index.html"
        if not path.exists():
            stale.append(str(path.relative_to(SITE)))
            if args.check:
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(formalism_page_shell(t), encoding="utf-8")
    # Generated pages found on disk get the shared chrome even on runs without --formalisms.
    pages = dict(PAGES)
    for page in sorted(SITE.glob("formalisms/*/index.html")):
        if "@formalism:start" in page.read_text(encoding="utf-8"):
            pages.setdefault(f"/{page.parent.relative_to(SITE).as_posix()}/", page.relative_to(SITE).as_posix())

    for url, rel in pages.items():
        path = SITE / rel
        text = path.read_text(encoding="utf-8")
        new = replace_block(text, "head", head_html(), rel)
        new = replace_block(new, "header", header_html(url), rel)
        new = replace_block(new, "footer", footer_html(url), rel)
        if url == "/methods/reference/" and args.foundations:
            new = replace_block(new, "foundations", foundations_html(args.foundations), rel)
        if url == "/methods/replications/" and replications:
            new = replace_block(new, "replications", replications_html(*replications), rel)
        if url in generated:
            new = replace_block(new, "formalism", formalism_page_body(generated[url]), rel)
        if url == "/formalisms/" and types:
            new = replace_block(new, "formalisms", formalisms_list_html(types), rel)
        if url == "/changelog/" and args.changelog:
            new = replace_block(new, "changelog", changelog_html(args.changelog), rel)
        bad = [h for h in re.findall(r'href="([^"]*)"', new) if not re.match(r"(https?:|mailto:|/|#)", h)]
        if bad:
            raise SystemExit(f"{rel}: links that aren't a URL, a /path or an #anchor: {bad}")
        if new != text:
            stale.append(rel)
            if not args.check:
                path.write_text(new, encoding="utf-8")

    if generated:
        import datetime

        target = SITE / "sitemap.xml"
        text = target.read_text(encoding="utf-8")
        new = sitemap_with([f"https://latris.app{u}" for u in generated], text, datetime.date.today().isoformat())
        if new != text:
            stale.append("sitemap.xml")
            if not args.check:
                target.write_text(new, encoding="utf-8")

    if args.llms:
        target = SITE / "llms.txt"
        new = llms_txt(args.llms)
        if target.read_text(encoding="utf-8") != new:
            stale.append("llms.txt")
            if not args.check:
                target.write_text(new, encoding="utf-8")

    verb = "out of date" if args.check else "updated"
    print(f"{len(stale)} page(s) {verb}" + (": " + ", ".join(stale) if stale else ""))
    return 1 if (args.check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
