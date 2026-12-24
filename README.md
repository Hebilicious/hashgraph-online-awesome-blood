<p align="center">
  <br>
  <img width="92" src="https://awesome.re/badge.svg" alt="Awesome">
  <br>
</p>

<h1 align="center">Awesome Blood</h1>

<p align="center">A curated list of resources for the Blood programming language.</p>

<p align="center">
  <img src="assets/blood.svg" alt="Blood" width="320">
</p>

<p align="center">
  <a href="#contributing"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome"></a>
  <a href="https://opensource.org/licenses/Apache-2.0"><img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="License: Apache 2.0"></a>
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Canonical-anomalyco%2Fblood-24292f" alt="Canonical Blood repository"></a>
</p>

<p align="center">
  Blood is a systems programming language that compiles to native code and WebAssembly, with compile-time ownership checks, typed effects, structured concurrency, incremental tooling, and a batteries-included first-party package ecosystem.
</p>

> [!WARNING]
> **Blood is early pre-alpha and will change a lot, with no backward compatibility before 1.0.** The ownership checker has known gaps. The cryptography and TLS are unaudited. **Do not use them in production.** Review the upstream security policy and release notes before experimenting.

This catalog covers only Anomaly's Blood at [`anomalyco/blood`](https://github.com/anomalyco/blood) and [`blood-lang.org`](https://blood-lang.org/). It does not cover unrelated projects named Blood, including the separate `jkindrix/blood` research compiler.

The ecosystem is new, so this list intentionally starts small and authoritative. Entries favor canonical documentation, verified public project resources, and clearly labeled independent coverage over exhaustive deep links or speculative ecosystem padding.

The README is the human-readable source catalog. `blood.json` is the generated machine-readable index for registry and automation consumers. Resource authors can also publish reusable metadata in their own repositories with the [`blood-resource.json` manifest specification](docs/resource-manifest.md).

## Contents

- [Official](#official)
- [Documentation](#documentation)
- [Compiler & Toolchain](#compiler--toolchain)
- [Standard Library & Packages](#standard-library--packages)
- [Editor & IDE](#editor--ide)
- [Command-Line Tools](#command-line-tools)
- [Examples & Demos](#examples--demos)
- [Benchmarks & Verification](#benchmarks--verification)
- [Community](#community)
- [Articles & Media](#articles--media)
- [Contributing](#contributing)

---

## Official

- [Blood GitHub Repository](https://github.com/anomalyco/blood) - Canonical source for the self-hosting compiler, standard library, first-party packages, examples, and command-line tools.
- [Blood Security Policy](https://github.com/anomalyco/blood/blob/dev/.github/SECURITY.md) - Official vulnerability-reporting process and candid boundaries for memory safety, cryptography, TLS, and pre-alpha gaps.
- [Blood v0.0.20 Release](https://github.com/anomalyco/blood/releases/tag/v0.0.20) - Latest pre-alpha patch release notes with supported platforms, checksums, cryptography caveats, and upgrade notes.
- [Blood Website](https://blood-lang.org/) - Official overview with installation, a feature tour, interactive examples, benchmark highlights, and community links.

## Documentation

- [Blood Guides](https://github.com/anomalyco/blood/blob/dev/docs/guide/README.md) - Index of the offline `blood guide` reference cards covering syntax, ownership, effects, packages, testing, UI, performance, FFI, and style.
- [Build Targets](https://github.com/anomalyco/blood/blob/dev/docs/targets.md) - Supported compilation targets, output kinds, platform prerequisites, and experimental target status.
- [Effects Guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/effects.md) - How `needs`, `fails`, `provide`, services, and layers make side effects explicit and tests deterministic.
- [Ownership Guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/ownership.md) - Blood's lifetime-free ownership model, borrowing modes, linear types, views, and cloning rules.
- [Packages Guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/packages.md) - How manifests, workspaces, dependencies, capabilities, and the first-party package inventory fit together.

## Compiler & Toolchain

- [Blood Coding-Agent Skill](https://github.com/anomalyco/blood/blob/dev/skills/blood/SKILL.md) - Official agent instructions and checked examples for writing, testing, and shipping Blood code.
- [Compiler Source](https://github.com/anomalyco/blood/blob/dev/compiler/README.md) - Self-hosting Blood compiler implementation with a pipeline map covering parsing, checking, ownership, code generation, linking, diagnostics, linting, and LSP.

## Standard Library & Packages

- [batatui](https://github.com/orhun/batatui) - Terminal UI library for Blood, ported from Ratatui.
- [First-Party Packages](https://github.com/anomalyco/blood/blob/dev/pkg/README.md) - Inventory of official packages for UI, databases, networking, data formats, compression, media, math, testing, and systems integration.
- [Standard Library](https://github.com/anomalyco/blood/blob/dev/std/README.md) - Core standard library source and layout for collections, text, math, compression, host services, concurrency, runtime, and testing.
- [UI Package](https://github.com/anomalyco/blood/blob/dev/pkg/ui/README.md) - Native GPU UI library with layout, text, controls, accessibility, animation, desktop, mobile, and browser hosts.

## Editor & IDE

- [Editor Support](https://github.com/anomalyco/blood/blob/dev/editors/README.md) - Official index of Blood syntax grammars and editor integrations for TextMate-compatible editors, Zed, Neovim, and Tree-sitter.
- [Tree-sitter Grammar Mirror](https://github.com/anomalyco/tree-sitter-blood) - Generated parser mirror used by editor integrations that need a directly compilable Tree-sitter grammar.

## Command-Line Tools

- [bawk](https://github.com/anomalyco/blood/blob/dev/apps/bawk2/README.md) - POSIX awk interpreter written in Blood, with source, build steps, and tests.
- [bdu](https://github.com/anomalyco/blood/blob/dev/apps/bdu/README.md) - Interactive and scriptable disk-usage analyzer with install options, a flag reference, and ncdu import and export.
- [bfd](https://github.com/anomalyco/blood/blob/dev/apps/bfd/README.md) - fd-compatible file finder with build steps, a flag reference, and documented differences from fd.
- [bgrep](https://github.com/anomalyco/blood/blob/dev/apps/bgrep/README.md) - ripgrep-compatible code searcher with install options, a flag reference, and documented limits.
- [bjq](https://github.com/anomalyco/blood/blob/dev/apps/bjq/README.md) - jq-compatible JSON processor with documented limits, differences from jq, and conformance and benchmark commands.

## Examples & Demos

- [EasyRacer Examples](https://github.com/anomalyco/blood/tree/dev/examples/easyracer) - Fifteen structured-concurrency scenarios implemented with Blood tasks, cancellation, and HTTP.
- [Everyday API Benchmark Apps](https://github.com/anomalyco/blood/blob/dev/bench/everyday/README.md) - Three offline-tested applications demonstrating ETL, a Todo backend, and webhook ingress with SQLite and HTTP.
- [Examples Index](https://github.com/anomalyco/blood/blob/dev/examples/README.md) - Curated index of starter programs, standalone examples, and benchmark applications with build instructions.
- [Starter Examples](https://github.com/anomalyco/blood/tree/dev/skills/blood/examples) - Checked small programs covering output, CLI parsing, I/O, maps, sorting, typed failures, derives, structs, and generics.

## Benchmarks & Verification

- [Blood Benchmarks](https://github.com/anomalyco/blood-benchmarks) - Standalone reproducible benchmark repository comparing Blood with Rust, C, C++, Go, Zig, and Rattle, including losses and noise disclosures.
- [Verification Library](https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md) - Pure Blood property-based, differential, simulation, model-checking, conformance, refinement, liveness, and concurrency exploration engines.
- [WebAssembly Benchmarks](https://github.com/anomalyco/blood/blob/dev/bench/wasm/README.md) - Six-workload Blood-versus-Rust freestanding wasm comparison with parity checks, anti-cheat gates, and size accounting.

## Community

- [GitHub Issues](https://github.com/anomalyco/blood/issues) - Official issue tracker for bug reports and ideas; upstream currently does not accept outside pull requests.
- [Hacker News Launch Discussion](https://news.ycombinator.com/item?id=51013015) - Public community discussion of the first public pre-alpha release, including questions and criticism.
- [Official Discord](https://discord.gg/blood-lang) - Official Discord invite linked from the Blood website for community discussion.

## Articles & Media

- [Ratcast Interview](https://ratcast.fm/episodes/kit-langton) - Kit Langton discusses Blood's design, agent-assisted development workflow, and content-addressed compiler ideas.
- [Sulat Hands-On Report](https://news.sulat.com/2026/12/11/blood-language/) - Independent hands-on report covering bgrep behavior, output parity, and early tool performance.
- [TechMeasured Blood 0.0.19 Overview](https://techmeasured.com/repos/anomaly-blood-language-0-0-19-compiler-source-pre-alpha-what-it-does-limits) - Independent sourced overview of the first public pre-alpha release, performance claims, provenance caveats, and stated limits.
- [Ziverge Agentic Languages Analysis](https://ziverge.com/blog/does-your-coding-agent-need-its-own-programming-language/) - Independent analysis of Blood and other agent-oriented languages, written before the compiler source release and useful for design context rather than current API details.

Independent articles are context, not canonical documentation. Prefer the official guides, release notes, and security policy for current language behavior.

## Contributing

Contributions are welcome. Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request. In short: add one authoritative resource per line, use HTTPS canonical links, keep descriptions concise, preserve alphabetical order, and validate your change offline. Authors with a public `blood-resource.json` manifest can link it in the pull request as additional machine-readable metadata.

Every pull request author must star this repository before merge. The trusted automation publishes both the catalog contribution gate and the repository star requirement on the pull request head without executing pull-request code.

## License

This list and its validation automation are available under the [Apache License 2.0](LICENSE), matching the licensing pattern used by the sibling Awesome catalog infrastructure.

Blood itself is a separate project with its own license and terms. Linked resources remain the property of their respective owners. The Blood logo in `assets/blood.svg` is copied from the MIT-licensed [`anomalyco/blood`](https://github.com/anomalyco/blood) repository.
