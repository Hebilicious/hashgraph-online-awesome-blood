# Blood Resource Manifest Specification

Version: `1.1.0`

A Blood resource manifest is a small JSON document that a resource author keeps in the resource's own repository. It gives catalogs, registries, documentation indexes, and other ecosystem tooling a stable machine-readable description of the resource without requiring those consumers to infer metadata from a README.

The canonical filename is **`blood-resource.json`**. Place it at the root of the resource repository. For a resource maintained in a subdirectory of a monorepo, place it at that resource's root directory and link to the exact file when submitting the resource.

The name is intentionally not `blood.json`: in this repository, `blood.json` is the generated Awesome Blood catalog feed. The manifest format also stays independent of Blood's own package-manager configuration.

## Non-goals and trust boundary

A manifest is **author-supplied metadata**. It is not:

- a trust score, scan verdict, audit result, ownership verification, or endorsement;
- a Blood package-manager manifest or build file;
- proof that listed commands are safe, current, or correct;
- a replacement for maintainer review of an Awesome Blood listing.

Consumers must validate the document shape and then treat every descriptive field as an unverified author assertion. Consumers must not execute `usage.commands`; commands are display data for a human reader. If a consumer renders them, it must preserve context and safety notes rather than presenting them as a one-click installer.

Authors must not put access tokens, credentials, private URLs, email addresses, or other private personal data in a manifest. Manifests are designed for public ecosystem metadata.

## File shape

The document must be UTF-8 JSON without a byte-order mark, with one top-level object. Unknown top-level and nested properties are rejected so consumers do not silently misread a different format. Text fields must not have leading or trailing whitespace.

Use the canonical schema in local validation:

- Human specification: this document
- JSON Schema: [`schema/blood-resource-v1.1.0.schema.json`](../schema/blood-resource-v1.1.0.schema.json)
- Valid example: [`examples/blood-resource.example.json`](../examples/blood-resource.example.json)

The schema filename carries the exact specification version so future versions can coexist at distinct canonical URLs. The canonical `$schema` value uses `raw.githubusercontent.com` because it is a machine-retrievable schema identifier, not a human catalog resource link; the catalog's raw-host restriction still applies to resource URLs inside manifests. The `main` branch is the published source of truth. Consumers that require immutable bytes should vendor the schema or pin a commit of this repository.

A minimal manifest is:

```json
{
  "$schema": "https://raw.githubusercontent.com/hashgraph-online/awesome-blood/main/schema/blood-resource-v1.1.0.schema.json",
  "specVersion": "1.1.0",
  "name": "blood-csv",
  "kind": "package",
  "summary": "CSV parsing and encoding utilities for Blood applications.",
  "url": "https://github.com/example/blood-csv"
}
```

## Required fields

| Field | Type | Requirement |
| --- | --- | --- |
| `specVersion` | string | Must be exactly `1.0.0` for this specification. Consumers that do not support the value must reject the manifest rather than partially interpret it. |
| `name` | string | Human-readable resource name, 2-100 characters, plain text with no HTML or control characters. |
| `kind` | string | One of the resource kinds defined below. Choose the primary use, not every possible use. |
| `summary` | string | One concise factual sentence, 20-280 characters, ending in a period. Describe what the resource is; do not use promotional or ranking claims. |
| `url` | string | Canonical public HTTPS URL for the resource. |

## Resource kinds

| `kind` | Intended resources | Awesome Blood section mapping |
| --- | --- | --- |
| `documentation` | Guides, references, tutorials, and explanatory documentation | `Documentation` |
| `toolchain` | Compiler, build, install, LSP, and maintainer-facing toolchain resources | `Compiler & Toolchain` |
| `package` | Libraries and reusable packages | `Standard Library & Packages` |
| `editor` | Grammars, editor extensions, IDE configuration, and language-client integrations | `Editor & IDE` |
| `cli-tool` | User-facing command-line applications | `Command-Line Tools` |
| `example` | Runnable examples, demos, and sample applications | `Examples & Demos` |
| `benchmark` | Benchmark suites, methodology, and verification artifacts | `Benchmarks & Verification` |
| `community` | Discussion spaces, issue trackers, forums, and community hubs | `Community` |
| `media` | Articles, talks, videos, podcasts, and reviews | `Articles & Media` |
| `other` | A public Blood resource that does not fit the other kinds | Maintainer review chooses the catalog section |

The mapping is advisory. Awesome Blood maintainers still decide whether and where a resource is listed. The catalog's `Official` section is a provenance distinction rather than a resource kind; official resources use the most specific kind above, or `other` when none fits.

## Optional fields

| Field | Type | Meaning |
| --- | --- | --- |
| `$schema` | string | Canonical JSON Schema URL. Recommended so editors can provide validation and completion. When present, it must be the exact canonical URL for this specification version; the JSON Schema itself enforces that value. |
| `version` | string | Semantic version of the resource itself. |
| `repository` | object | Source repository metadata. Version 1 supports `{"type":"git","url":"https://..."}`. |
| `homepage` | string | Public project homepage when distinct from `url`. |
| `documentation` | string | Public documentation URL. |
| `license` | string | SPDX license expression, such as `MIT OR Apache-2.0`, when the resource has one. Omit it when unknown rather than guessing. |
| `icon` | string | HTTPS URL of the square resource logo (SVG, PNG or WebP, at least 128×128 pixels recommended), introduced in version 1.1.0. Catalogs show it on cards and the detail page. Host it at a stable URL such as a `raw.githubusercontent.com` path inside the resource repository. |
| `screenshots` | array | Up to 6 screenshots or rendered-output previews, introduced in version 1.1.0. Each entry requires `url` (HTTPS image URL) and `alt` (plain-text description of what the image shows); `caption` is optional display text. |
| `blood` | object | Blood compatibility metadata; see below. |
| `platforms` | array | Supported runtime platforms, at most 7. Version 1 values are `linux`, `macos`, `windows`, `wasm`, `web`, `ios`, and `android`. |
| `maturity` | string | Author-declared maturity: `experimental`, `alpha`, `beta`, `stable`, or `archived`. Consumers must label this as author-declared. |
| `topics` | array | Lowercase topic slugs for search and filtering, at most 12. |
| `maintainers` | array | Public maintainer identities, at most 10. Each entry requires a GitHub login in `github`; `name` is optional display text. |
| `usage` | object | Human-readable usage summary and up to 8 optional copyable commands. |
| `safety` | object | Up to 5 safety notes that readers should see beside the resource. |
| `links` | array | Up to 12 additional labeled links with a `kind` of `documentation`, `download`, `source`, `release`, `demo`, `article`, `video`, `discussion`, or `other`. |

All optional URL fields must be canonical public HTTPS URLs. Do not use URL shorteners, credentials in URLs, IP-literal hosts, tracking parameters, mirrors, or unnecessary redirects.

`icon` and `screenshots` image URLs are media assets, not resource links: stable raw-content hosts such as `raw.githubusercontent.com` are allowed and recommended for them, because catalogs proxy or hotlink the image bytes rather than sending readers to the URL. Image URLs should end in the image extension (`.svg`, `.png` or `.webp` for icons; those plus `.jpg`, `.jpeg` or `.gif` for screenshots) so consumers can render them without content sniffing.

For `platforms`, `wasm` means portable WebAssembly output and `web` means a browser-hosted integration or application environment. A browser-targeted resource can declare both when both apply.

## Blood compatibility metadata

The optional `blood` object can contain:

| Field | Meaning |
| --- | --- |
| `minVersion` | Lowest semantic-versioned Blood release the author expects the resource to work with. |
| `maxVersion` | Highest semantic-versioned Blood release the author expects the resource to work with. If both bounds are present, `minVersion` must not be greater than `maxVersion`. |
| `testedVersions` | Up to 20 exact Blood versions the author says were tested, such as `0.0.20`. |
| `notes` | Plain-text compatibility notes. |

Blood is pre-alpha and has no backward-compatibility guarantee before 1.0. Therefore `testedVersions` is usually more honest than a broad compatibility claim. Do not imply that a pre-alpha compiler, package, ownership checker, cryptography, or TLS implementation is production-ready.

## Usage and safety metadata

`usage.summary` explains how a person uses the resource. `usage.commands` may contain up to eight labeled commands:

```json
{
  "usage": {
    "summary": "Add the package to a Blood workspace, then import the CSV reader from the documented package API.",
    "commands": [
      {
        "label": "Add dependency",
        "command": "blood pkg add blood-csv"
      }
    ]
  }
}
```

Commands must be single-line text and omit shell prompts such as `$ `. They are not executable automation input. Catalogs and registries must not run them as part of validation. Renderers must preserve them as escaped inert text and must not turn them into executable widgets.

Use `safety.notes` for concise, resource-specific cautions. For most early ecosystem resources, a note should acknowledge the relevant pre-alpha or unaudited upstream boundary when it applies. Do not use the field for marketing or blanket claims of safety.

## Validation

The validation script is offline. It checks JSON Schema constraints plus Awesome Blood URL policy, UTF-8 byte-order marks, surrounding whitespace, single-sentence summaries, duplicate maintainer and link entries, ordered version bounds, and copyable-command hygiene.

From a clone of this repository:

```bash
python3 -m pip install --disable-pip-version-check --no-input --only-binary=:all: -r requirements-dev.txt
python3 scripts/validate-resource-manifest.py /path/to/your/project/blood-resource.json
```

A valid document prints:

```text
OK: /path/to/your/project/blood-resource.json is a valid Blood resource manifest
```

Validation proves shape and policy conformance only. It does not prove that the resource exists, that commands work, that version claims are accurate, or that the resource is safe.

## Submitting a resource to Awesome Blood

`README.md` remains the human-reviewed source catalog. A manifest is optional supporting metadata, not a parallel submission queue.

To propose a resource:

1. Add `blood-resource.json` to the resource repository and validate it.
2. Open an Awesome Blood pull request with the ordinary one-line README entry.
3. In the pull request body, include the canonical manifest URL when one exists.
4. Keep the README description factual even if the manifest contains richer usage or safety metadata.

Maintainers may use the manifest to understand the resource and may ask for corrections, but they do not execute manifest commands or treat author declarations as verification. A manifest does not exempt a listing from the scope, quality, canonical-link, or safety-framing rules in [`CONTRIBUTING.md`](../CONTRIBUTING.md).

Version 1 deliberately does not copy manifest URLs or manifest contents into `blood.json`. The canonical filename lets consumers probe a resource repository directly, while keeping the Awesome Blood README entry minimal and avoiding a second catalog-controlled copy that can drift. A future specification or registry backend can add a reviewed machine-readable manifest-link mechanism if direct discovery proves insufficient.

## Versioning policy

Version `1.0.0` is the first stable manifest contract. Version `1.1.0` adds the optional `icon` and `screenshots` fields and accepts every document version 1.0.0 accepts; existing 1.0.0 manifests remain valid without changes. A future incompatible change must use a new `specVersion` and a new versioned schema filename so both versions remain available at distinct canonical URLs. The validator selects the schema from the manifest's `specVersion`, so it validates 1.0.0 and 1.1.0 documents against their own contracts. Consumers should pin validation to the schema for the manifest version they intend to consume and should surface unsupported versions as validation errors.

Small corrections to this document that do not change accepted JSON documents may be made without a version bump. Changes to required fields, field meanings, enumerations, validation constraints, or the closed-object policy require a specification-version decision in review.
