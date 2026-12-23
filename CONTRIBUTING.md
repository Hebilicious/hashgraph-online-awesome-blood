# Contributing to Awesome Blood

Thank you for helping curate high-quality resources for the Blood programming language.

Blood is early pre-alpha and its ecosystem is new. This catalog therefore favors a small number of accurate, useful, canonical resources over exhaustive or speculative listings.

## Scope and disambiguation

This repository covers only Anomaly's Blood:

- Canonical repository: <https://github.com/anomalyco/blood>
- Canonical website: <https://blood-lang.org>

Do not add unrelated projects named Blood. In particular, `jkindrix/blood` is a separate research compiler and is outside this catalog's scope. Pull requests that confuse the two projects will be rejected.

## Before you submit

1. **Search first** — make sure the resource is not already listed under another name or URL.
2. **Use the canonical destination** — link to the official project page, source repository, documentation file, release, or publication rather than a mirror, redirect, or URL shortener.
3. **Verify relevance** — confirm that the resource is specifically about Anomaly's Blood and that it is publicly accessible.
4. **Check currency** — because Blood is pre-alpha, confirm that the resource is not superseded by current upstream documentation.
5. **Respect the safety framing** — do not describe Blood, its ownership checker, cryptography, or TLS as production-ready. Upstream explicitly warns that cryptography and TLS are unaudited and not for production use.

## Entry format

Every catalog entry must be exactly one Markdown list line:

```markdown
- [Resource Name](https://example.com/canonical-resource) - Concise one-sentence description.
```

Requirements:

- Use `- [Name](URL) - Description.` exactly; do not wrap entries across lines.
- Use HTTPS only.
- Do not use credentials in URLs, IP-literal hosts, URL shorteners, tracking parameters, or unnecessary redirects.
- Prefer canonical GitHub or official project URLs when those exist.
- Deep links into `anomalyco/blood` should use the canonical `dev` branch. The stale `main` branch may contain pre-release placeholder content.
- Keep descriptions factual, concise, and one sentence. Describe what the resource is, not why it is exciting.
- Do not use HTML, images, badges, or multi-paragraph text inside a catalog entry.
- Do not duplicate a display name or canonical URL.
- Add the entry to the most specific existing section and keep that section alphabetically sorted case-insensitively.

## Sections

Use these sections only:

1. `Official` — canonical project, website, release, and safety resources.
2. `Documentation` — official language, tooling, platform, and package documentation.
3. `Compiler & Toolchain` — compiler, build, install, language-server, and maintainer-facing toolchain resources.
4. `Standard Library & Packages` — the standard library and first-party or significant third-party packages.
5. `Editor & IDE` — syntax grammars, editor extensions, LSP configuration, and IDE setup.
6. `Command-Line Tools` — substantial user-facing command-line applications written in Blood.
7. `Examples & Demos` — sample applications, tutorials with runnable code, and demonstrations.
8. `Benchmarks & Verification` — benchmark suites, methodology, formal or property-based verification resources.
9. `Community` — official discussion spaces, issue trackers, and significant public discussion.
10. `Articles & Media` — substantial independent articles, talks, videos, podcasts, or measured reviews.

If a category has no sufficiently verified resources, leave it empty with an italic emerging-category note rather than padding it. Do not invent projects, tutorials, or packages.

## Quality bar

Accepted resources should be at least one of the following:

- authoritative upstream documentation or source;
- an official release, benchmark, example, editor integration, or community space;
- a substantive independent resource with clear authorship and enough technical detail to be useful;
- a public discussion or article that is significant for understanding adoption, criticism, or limitations.

Avoid:

- dead links, placeholder repositories, or generated content with no original technical substance;
- resources that copy upstream documentation without adding value;
- unsourced performance claims presented as independent measurements;
- promotional pages that omit Blood's pre-alpha status or safety limitations;
- paid-placement language, sponsorship implications, or ranking claims;
- installer commands pasted into this repository's documentation. Link to upstream instructions instead of re-hosting executable installation steps.

## Optional resource manifests

Authors can publish reusable machine-readable metadata in their own resource repository as `blood-resource.json`. The format is defined by the [Blood Resource Manifest Specification](docs/resource-manifest.md), validated by `scripts/validate-resource-manifest.py`, and demonstrated in `examples/blood-resource.example.json`.

A manifest is optional supporting metadata. `README.md` remains the reviewed source catalog, and a manifest does not bypass the quality bar or maintainer review. When a resource has one, include its canonical manifest URL in the pull request body. Maintainers use manifests as descriptive author input only; they do not execute commands from them or treat author-declared maturity, compatibility, or safety fields as verification.

## Pull request requirements

Include in the pull request body:

- the resource URL;
- the canonical `blood-resource.json` URL when the resource has one;
- the section where it belongs;
- why the resource is authoritative, substantive, or otherwise useful;
- how you verified that it concerns Anomaly's Blood and is publicly accessible.

Every pull request author must star this repository before merge. The `Repository Star Requirement` status is automated; star the repository and wait for the next refresh if it is failing. GitHub automation accounts are exempt because they cannot star repositories.

Trusted catalog automation also publishes a `Blood Contribution Gate` status and an idempotent pull-request comment. That workflow uses `pull_request_target` for write access, checks out only the default branch, and treats fork README content as inert data. It never executes contributor code.

## Offline validation

Use Python 3.12.10 (`.python-version`) and install the pinned development dependency without running package scripts:

```bash
python3 -m pip install --disable-pip-version-check --no-input --only-binary=:all: -r requirements-dev.txt
```

Run the offline checks before opening a pull request:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check-alphabetical.py README.md
python3 scripts/validate-catalog.py README.md
python3 scripts/validate-contribution.py --base-ref origin/main
python3 scripts/generate_blood_json.py --check
python3 scripts/validate-resource-manifest.py examples/blood-resource.example.json
```

The checks are offline. `validate-contribution.py` reads the base README through local git objects and does not use the network. In a fresh clone, fetch the base branch first if your local clone does not already have it.

`README.md` is the source catalog. Regenerate the machine-readable index after changing it and include the `blood.json` diff in the same pull request:

```bash
python3 scripts/generate_blood_json.py
```

## Network-using audits

`scripts/audit-links.py` is a scheduled maintainer audit and is not required for ordinary local validation. It probes catalog URLs and writes JSON and Markdown reports. Do not run installers or execute code from linked resources merely to validate a link.

## Automation and security rules for maintainers

- Keep GitHub Actions pinned to immutable full-length commit SHAs, with the reviewed version in a trailing comment.
- Keep workflow permissions least-privilege. Start with `permissions: {}` when a workflow does not need repository content access.
- Never check out fork code in a `pull_request_target` workflow.
- Never pass contributor-controlled text to a shell, JavaScript evaluation, or HTML rendering path.
- Treat report artifacts as untrusted input even when they were generated earlier in the same workflow.
- Do not add secrets to validation workflows. The automation is designed to use only the ordinary `GITHUB_TOKEN`.
- Do not weaken these rules without documenting the trust boundary in the workflow file.

## License

By contributing, you agree that your contribution is provided under the Apache License 2.0, consistent with [`LICENSE`](LICENSE).
