<p align="center">
  <br>
  <img width="92" src="https://awesome.re/badge.svg" alt="Awesome">
  <br>
</p>

<h1 align="center">Awesome Blood</h1>

<p align="center">A curated list of guides, packages, tools, and examples for the Blood programming language.</p>

<p align="center">
  <a href="https://hol.org/blood-lang?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=blood&amp;utm_content=banner">
    <img src="assets/awesome-blood-hol.png" alt="Awesome Blood by HOL" width="960">
  </a>
</p>

<p align="center">
  <a href="#contributing"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="License: Apache 2.0"></a>
  <a href="https://hol.org/blood-lang?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=blood&amp;utm_content=badge"><img src="https://img.shields.io/badge/Browse-Registry-green" alt="Browse the HOL Blood registry"></a>
  <a href="https://github.com/hashgraph-online/awesome-blood/actions/workflows/catalog-quality.yml"><img src="https://github.com/hashgraph-online/awesome-blood/actions/workflows/catalog-quality.yml/badge.svg?branch=main" alt="Catalog quality status"></a>
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Canonical-anomalyco%2Fblood-dc1f3a" alt="Canonical Blood repository"></a>
  <a href="https://github.com/sponsors/hashgraph-online"><img src="https://img.shields.io/badge/Sponsor%20HOL-GitHub%20Sponsors-ea4aaa" alt="Sponsor HOL on GitHub"></a>
</p>

<p align="center">
  Blood is a systems programming language that compiles to native code and WebAssembly, with compile-time ownership checks, typed effects, structured concurrency, incremental tooling, and a batteries-included first-party package ecosystem.
</p>

<p align="center">
  <a href="https://hol.org/blood-lang?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=blood&amp;utm_content=search"><strong>Search the registry on HOL</strong></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/hashgraph-online/blood-scanner"><strong>Scan a Blood project</strong></a>
  &nbsp;·&nbsp;
  <a href="#contributing">Add a resource</a>
  &nbsp;·&nbsp;
  <a href="https://hol.org/guard/blood?claim=&amp;utm_source=github&amp;utm_medium=readme&amp;utm_campaign=blood&amp;utm_content=claim_quick_link">Claim your listing</a>
</p>

> [!WARNING]
> **Blood is early pre-alpha and will change a lot, with no backward compatibility before 1.0.** The ownership checker has known gaps. The cryptography and TLS are unaudited. **Do not use them in production.** Review the upstream security policy and release notes before experimenting.

| Choosing a package? | Maintaining one? |
| --- | --- |
| [Browse the HOL Blood registry](#registry--catalog-data). Select **Scanned**, filter by platform, bookmark a shortlist, then open a project to read reviews or ask a question. | [Run Blood Scanner locally](https://github.com/hashgraph-online/blood-scanner#install) or [add it to pull requests](https://github.com/hashgraph-online/blood-scanner#github-action). Check dependency pins, shell commands and native code before you merge. |

<div align="center">

<!-- hol-sponsors:start -->
### Sponsors

#### Platinum sponsors

<p align="center">
<a href="https://ansinfo.ai/"><img src="assets/ans-sponsor-platinum.svg" alt="ANS" width="240" height="96" /></a>&nbsp;&nbsp;&nbsp;<a href="https://www.godaddy.com/"><img src="assets/godaddy-sponsor-platinum.svg" alt="GoDaddy" width="240" height="96" /></a>
</p>
<!-- hol-sponsors:end -->

<p align="center">
<a href="https://hol.org/ans/kickoff?from=awesome-blood&amp;at=readme"><img src="assets/ans-community-kickoff.png" alt="ANS Community Kickoff, a free online event on January 13, 2027, 12–2 PM ET. RSVP on Luma." width="720"></a><br>
<sub>Hosted by the Agent Name Service (ANS) Technical Steering Committee and HOL.</sub>
</p>

<sub>Thank you to our sponsors for supporting this list. Some sponsor links are referral links.<br>Sponsorship does not add a project to the list, change its position or affect its scan score.</sub>

<a href="https://hol.org/advertise"><img src="https://img.shields.io/badge/Become_a_sponsor-hol.org%2Fadvertise-1e3970?style=flat" alt="Become a sponsor" height="22"></a>

</div>

## Contents

- [Start Here](#start-here)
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
- [Registry & Catalog Data](#registry--catalog-data)
- [Claim Your Listing](#claim-your-listing)
- [Scans and Scores](#scans-and-scores)
- [Contributing](#contributing)
- [Support This List](#support-this-list)
- [License](#license)

---

## Start Here

| If you want to | Go to |
| --- | --- |
| Get an overview and install Blood | [Official](#official) |
| Learn syntax, ownership, and effects | [Documentation](#documentation) |
| Read or run working programs | [Examples & Demos](#examples--demos) |
| See what a source scan covers | [Walk through a scan report](#scans-and-scores) |
| Find a library for your project | [Standard Library & Packages](#standard-library--packages) |
| Set up your editor | [Editor & IDE](#editor--ide) |
| Give a coding agent the official Blood instructions | [Compiler & Toolchain](#compiler--toolchain) |
| Check performance claims and their limits | [Benchmarks & Verification](#benchmarks--verification) |
| Ask a question or report a bug | [Community](#community) |

### What this list covers

This catalog covers only Anomaly's Blood at [`anomalyco/blood`](https://github.com/anomalyco/blood) and [`blood-lang.org`](https://blood-lang.org/). It does not cover unrelated projects named Blood, including the separate `jkindrix/blood` research compiler.

The ecosystem is new, so this list intentionally starts small and authoritative. Entries favor canonical documentation, verified public project resources, and clearly labeled independent coverage over exhaustive deep links or speculative ecosystem padding.

## Official

- [Blood GitHub Repository](https://github.com/anomalyco/blood) - Canonical source for the self-hosting compiler, standard library, first-party packages, examples, and command-line tools.
- [Blood Security Policy](https://github.com/anomalyco/blood/blob/dev/.github/SECURITY.md) - Official vulnerability-reporting process and candid boundaries for memory safety, cryptography, TLS, and pre-alpha gaps.
- [Blood v0.0.20 Release](https://github.com/anomalyco/blood/releases/tag/v0.0.20) - Latest pre-alpha patch release notes with supported platforms, checksums, cryptography caveats, and upgrade notes.
- [Blood Website](https://blood-lang.org/) - Official overview with installation, a feature tour, interactive examples, benchmark highlights, and community links.

## Documentation

- [Blood Guides](https://github.com/anomalyco/blood/blob/dev/docs/guide/README.md) - Index of the offline `blood guide` reference cards covering syntax, ownership, effects, packages, testing, UI, performance, FFI, and style.
- [Bloodhound](https://github.com/dylang/bloodhound) - Syntax highlighting and code explanations for Blood files on GitHub.
- [Build Targets](https://github.com/anomalyco/blood/blob/dev/docs/targets.md) - Supported compilation targets, output kinds, platform prerequisites, and experimental target status.
- [Effects Guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/effects.md) - How `needs`, `fails`, `provide`, services, and layers make side effects explicit and tests deterministic.
- [Ownership Guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/ownership.md) - Blood's lifetime-free ownership model, borrowing modes, linear types, views, and cloning rules.
- [Packages Guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/packages.md) - How manifests, workspaces, dependencies, capabilities, and the first-party package inventory fit together.
- [The Blood Programming Language Guide](https://github.com/MLgentDev/blood-guide) - Community-maintained web edition of the `blood guide` reference with full-text search, linked chapters, and syntax highlighting.

## Compiler & Toolchain

- [Blood Anything](https://github.com/lw-xiong/blood-anything) - CLI that moves code from any language into Blood and verifies each port against the original with replay tests and a gate.
- [Blood Coding-Agent Skill](https://github.com/anomalyco/blood/blob/dev/skills/blood/SKILL.md) - Official agent instructions and checked examples for writing, testing, and shipping Blood code.
- [Blood Runes](https://github.com/aewing/blood-runes) - Port of the Svelte 5 compiler to Blood, with a type checker and a language server for Svelte, tested against the original compiler's output (pre-1.0, built with Blood `0.0.26`).
- [blood-esp](https://github.com/nskier/blood-esp) - Bare-metal ESP32-C6 (RV32IMAC) toolchain, peripheral access crate, HAL, Wi-Fi/TCP stack, and hardware benchmarks for stock Blood without ESP-IDF or FreeRTOS.
- [blood-preflight](https://github.com/lestercrafton/blood-preflight) - Cross-version Blood (`0.0.21` to `0.0.25`) compatibility checker, normalized JSON diagnostic adapter, `package.blood` capability auditor, and cross-language parse-error fix-hint engine (pre-alpha, tested on Blood `0.0.21`).
- [Bloodpack](https://github.com/ananjaemin/bloodpack) - Standalone React Native bundler written in pure Blood.
- [Compiler Source](https://github.com/anomalyco/blood/blob/dev/compiler/README.md) - Self-hosting Blood compiler implementation with a pipeline map covering parsing, checking, ownership, code generation, linking, diagnostics, linting, and LSP.
- [errpath](https://github.com/jagreehal/errpath-blood) - CLI that draws the error paths of Blood functions as statecharts, one chart per function, and traces an error through calls to where it starts.
- [vite-plugin-blood](https://github.com/blazee5/vite-plugin-blood) - Vite plugin that imports `.blood` files from TypeScript, compiling them to WebAssembly and generating type declarations.

## Standard Library & Packages
- [3Bloodicom](https://github.com/threebdev/3Bloodicom) - DICOM library and viewer for X-ray, CT and MRI in the browser, as one 680 KB script with no dependencies and every codec inside, not for diagnosis.
- [Affinity](https://github.com/phren0logy/blood-affinity) - Experimental CPU library for tokenizing text, reading SafeTensors weights and computing token embeddings.
- [aiconnect.blood](https://github.com/calionauta/aiconnect.blood) - Typed AI SDK for Blood connecting services to six LLM providers, with streaming and tool loops.
- [amqp.blood](https://github.com/infinitytmbots/amqp.blood) - RabbitMQ and AMQP 0-9-1 client library for Blood language.
- [aorte](https://github.com/elcoosp/aorte) - CLI experience layer for Blood with man pages, completions, config provenance, and a zero-allocation argv scanner.
- [aortix](https://github.com/pichxyaponn/aortix) - Zero-dependency HTTP/1.1 web framework for Blood (0.0.26) with AOT static dispatch, bounded chunked decoding, gzip compression, OpenAPI 3.1 + Scalar UI, and 422 schema validation.
- [Artery](https://github.com/DavideCarvalho/artery) - Batteries-included framework for Blood, with controllers, an ORM, an HTTP server and auth.
- [Avidity](https://github.com/phren0logy/blood-avidity) - Passage ranking library with lexical search and MaxSim reranking over supplied token embeddings.
- [bacnet.blood](https://github.com/Wobi848/bacnet.blood) - Pre-alpha BACnet/IP client library written in pure Blood that finds building automation devices, reads and writes values, and reads alarms, trend logs and schedules, tested against simulators only.
- [batatui](https://github.com/orhun/batatui) - Terminal UI library for Blood, ported from Ratatui.
- [Blood Native](https://github.com/erkamyaman/blood-native) - Early-alpha library for iOS and Android apps in Blood, drawn with native views through React Native's Fabric renderer and run with Expo.
- [blood-diameter](https://github.com/hyavari/blood-diameter) - Diameter (RFC 6733) message decoder, encoder and builder for Blood with `caps: []`, lookup by AVP name, and a reproducible benchmark against the Node and Go libraries.
- [blood-edict](https://github.com/ahmethacibalgil/blood-edict) - Pre-alpha authorization library for Blood with default-deny role and attribute rules, HTTP and MCP adapters, and policy checks built on `pkg/verify`.
- [blood-gtk](https://github.com/nskier/blood-gtk) - GTK4 and Libadwaita bindings, pure-Blood GIR/.ui code generator, and Elm-style declarative UI library for Blood.
- [blood-i18n](https://github.com/FernandoX7/blood-i18n) - Pure-Blood internationalization library (`caps: []`, zero FFI) for plurals, exact currencies, dates, units, RTL, Unicode MessageFormat 2.0, and structured HTML rendering across native and 0-import WebAssembly.
- [blood-instructor](https://github.com/Zul-Qarnain/blood-instructor) - Structured extraction library for Blood agents that validates OpenAI-compatible model JSON replies against a schema and retries with the exact validation errors.
- [blood-mail](https://github.com/simciudev/blood-mail) - Email library for Blood with an SMTP client, 11 provider APIs, HTML templates, and an in-memory test outbox.
- [blood-mcp-http](https://github.com/lestercrafton/blood-mcp-http) - Zero-capability MCP Streamable HTTP (2025-03-26 to 2026-07-28, stateful & stateless server/discover) engine, linear SessionLease/ResponsePermit core, Draft 2020-12 schema subset (389/389), and loopback bridge in Blood (v0.2.0, pre-alpha on 0.0.21, no TLS).
- [blood-meter](https://github.com/lestercrafton/blood-meter) - Overflow-safe micro-USD/token budget ledger (linear `BudgetTicket`), idempotent-safe retry and circuit-breaker classifier, and JSON Schema Draft 2020-12 validator subset in Blood (pre-alpha, tested on Blood `0.0.21`).
- [blood-scrub](https://github.com/lestercrafton/blood-scrub) - Pre-alpha Blood `0.0.25` tool that redacts secrets and personal data, strips invisible Unicode controls and flags known prompt injection patterns in agent payloads.
- [blood-solana](https://github.com/emberet/blood-solana) - Experimental, unaudited Solana library for addresses, legacy, v0 and v1 transactions, token accounts, JSON-RPC and live streams, with no signing or keys.
- [blood-supercluster](https://github.com/y0u-0/blood-supercluster) - Map point clustering for browsers and Node: Mapbox's supercluster with its loading rewritten in Blood, as WebAssembly or a native library.
- [blood-vad](https://github.com/y0u-0/blood-vad) - Voice activity detection for browsers and servers: Silero VAD in Blood, as WebAssembly or a native library.
- [blood-wayland](https://github.com/Levi1Queda/blood-wayland) - Wayland library and XML protocol scanner written in Blood, for native Linux windows and Wayland servers.
- [blood-web-md](https://github.com/raquezha/blood-web-md) - Experimental Markdown-to-HTML library for Blood-web, adding footnotes and native multi-language code highlighting.
- [blood_faker](https://github.com/Punit-Choudhary/blood_faker) - Synthetic test data library for Blood with seeded, repeatable generators for people, addresses, companies, internet names, text, and money that also work in property tests.
- [blood_iconify](https://github.com/vinny/blood-iconify) - Pure Blood port of Iconify: IconifyJSON parsing, alias resolution, transforms, SVG rendering, and offline caching.
- [Bloodbank](https://github.com/danielgtmn/bloodbank) - Experimental distributed document database written in Blood, modelled after Azure Cosmos DB, with Raft replication and an automatic index on every field.
- [Bloodcord](https://github.com/Logan9312/Bloodcord) - A Discord library for Blood.
- [bloodmq](https://github.com/t-tiger/bloodmq) - Job queue for Blood on Redis or Valkey that shares queues with BullMQ v6, with a dashboard and an in-memory store for tests.
- [BloodTorch](https://github.com/tribaxat/blood-torch) - Train small GPTs in Blood on CPU or CUDA, with no Python or PyTorch.
- [bloody-agents](https://github.com/hlix-ai/bloody-agents) - Blood-native framework for durable agents, workflows, and graphs that runs the same code natively and on Cloudflare Workers, Vercel, Netlify, and Deno.
- [bloody-impersonate](https://github.com/moxw/bloody-impersonate) - Experimental HTTP client library in pure Blood that reproduces browser TLS and HTTP/2 fingerprints, built on unaudited cryptography.
- [bloody-metal](https://github.com/poise52/bloody-metal) - Native Metal 4 (`MTL4*`) bindings for pre-alpha Blood `0.0.25` on Apple Silicon with linear GPU handles, mesh shaders, acceleration structures, timestamp counters, and an optional AppKit window layer.
- [bloodywasm](https://github.com/ilyasakin/bloodywasm) - Blood WebAssembly 1.0 and WASI Preview 1 runtime with native CLI, C ABI, zero-import Wasm-in-Wasm build, and npm, PyPI, NuGet, and Homebrew packages.
- [bloort](https://github.com/leomariga/bloort) - Simple yes/no and pick-from-a-list prompts for command-line programs, in pure Blood.
- [Blust](https://github.com/amragaey/blust) - Pre-alpha Express-style web framework for Blood with optional middleware packages and OpenAPI docs.
- [blxl](https://github.com/Kyza/blxl) - JPEG XL codec in Blood, with decoder, encoder, command-line tools and a WebAssembly converter.
- [bson.blood](https://github.com/infinitytmbots/bson.blood) - Pure-Blood BSON encoder, decoder, and MongoDB Extended JSON library.
- [bsoup](https://github.com/dallas-ng/bsoup) - Port of Python's Beautiful Soup that parses, searches, edits and prints HTML and XML.
- [cicatrix](https://github.com/elcoosp/cicatrix) - Incremental computation engine for Blood: memoized queries with dependency scars, red-green validation, early cutoff, durable CIC1 caches and an explainable trace.
- [Circulation](https://github.com/phren0logy/blood-circulation) - Local-first replication library for synchronizing append-only lists between peers without a central server.
- [clot](https://github.com/elcoosp/clot) - Native Blood ORM with typed queries, relations, versioned migrations, and a CLI on top of spatter and sql.
- [coag](https://github.com/elcoosp/coag) - Campaign engine for Blood's property-testing and fuzzing stack with a persistent minimised corpus, parallel coverage-guided campaigns, and replayable `bt1_` witnesses.
- [Czernina](https://github.com/immannino/czernina) - DuckDB adapter for the Blood `sql` package, using a C shim over `libduckdb`.
- [dag.blood](https://github.com/calionauta/dag.blood) - Durable DAG and cyclic-graph workflow engine and agent governance runtime for Blood, backed by SQLite with an embedded Datastar v1 dashboard.
- [datastar.blood](https://github.com/calionauta/datastar.blood) - Zero-dependency Datastar v1 SDK for Blood with an embedded v1.0.5 client bundle, typed attribute builders, and a built-in linter.
- [discord.blood](https://github.com/infinitytmbots/discord.blood) - Modular Discord API v10 bot library for Blood with typed events, slash commands, sharding, Opus/DAVE voice, Redis scaling, and offline testing for Blood language.
- [discord_rpc](https://github.com/nntechnn/discord_rpc) - Discord RPC (Discord Rich Presence) client written in Blood.
- [evm](https://github.com/AlifRetro19/blood-evm) - Read-only EVM JSON-RPC client for block number, native balance, and ERC-20 balanceOf over HTTP with exact U256 decimal output and no signing or keys.
- [ferrocal-blood](https://github.com/AzrielTheHellrazor/ferrocal-blood) - Zero-dependency CALPHAD computational thermodynamics, Scheil solidification, ESPEI Bayesian calibration, and KWN precipitation/diffusion suite in pure Blood (0.0.26).
- [Fibrine](https://github.com/elcoosp/fibrine) - CRDT library for Blood (LWW/MV registers, add-wins OR-Set, PN-counter, RGA text, collaborative documents, Merkle range sync) whose merge laws are proven in-language with pkg/verify.
- [First-Party Packages](https://github.com/anomalyco/blood/blob/dev/pkg/README.md) - Inventory of official packages for UI, databases, networking, data formats, compression, media, math, testing, and systems integration.
- [Fletch](https://github.com/jonathanperis/fletch) - Native 2D/3D game and graphics engine written in Blood.
- [graphql-blood](https://github.com/bl42/graphql-blood) - Experimental GraphQL server library for Blood with typed resolvers, DataLoader batching, and HTTP routing.
- [Heme](https://github.com/carlosxfelipe/heme) - FastAPI-inspired HTTP API framework for Blood with compile-time OpenAPI 3.1 schemas and Scalar docs.
- [hemocharts](https://github.com/fcaravaca/hemocharts) - Data visualization library for Blood with 35 chart types and a zero-dependency core.
- [hemocyte](https://github.com/Fred-grais/hemocyte) - Background job library for Blood that keeps jobs in the application's own PostgreSQL or SQLite database, with retries, delays, and transactional enqueueing.
- [holidays](https://github.com/dazaun/holidays-blood) - Pre-alpha library that calculates the public holidays and working days of 36 countries and their regions, compared line by line with the Python package it ports.
- [html-sanitizer.blood](https://github.com/distortriver/html-sanitizer.blood) - Allowlist HTML sanitizer for untrusted input, tested against known XSS payloads and not independently audited.
- [humanize.blood](https://github.com/infinitytmbots/humanize.blood) - Formats and parses human-readable numbers, byte sizes, durations, and relative times in Blood.
- [jsonschema-blood](https://github.com/Hebilicious/jsonschema-blood) - JSON Schema Draft 2020-12 validator written in Blood with arbitrary-precision decimals, multi-document registries, format assertions, and ECMA-262 regular expressions.
- [Kardio](https://github.com/dzmitrys-dev/kardio) - Pre-alpha web framework for Blood with an HTTP server, app scaffolding, code generators and contract checks that suggest patches.
- [libphonenumber.blood](https://github.com/distortriver/libphonenumber.blood) - Port of Google's libphonenumber for parsing, validating, and formatting phone numbers.
- [linq](https://github.com/dzmitrys-dev/linq-blood-lang) - LINQ-style query library for Blood, with a typed SQL builder for SQLite and PostgreSQL.
- [liquid](https://github.com/sebastienros/bouze/blob/main/pkg/liquid/README.md) - Zero-dependency Liquid template engine in pure Blood with no host capabilities (`caps: []`), configurable parser and runtime options, host hooks, and Golden Liquid compliance tests.
- [live.blood](https://github.com/calionauta/live.blood) - Typed live state codec and SSE transport for Blood servers and zero-import ui.web Wasm clients, with Native and Datastar wire formats.
- [mongo.blood](https://github.com/infinitytmbots/mongo.blood) - Pure-Blood MongoDB client with pooling, replica set failover & transactions for Blood language.
- [mqtt.blood](https://github.com/infinitytmbots/mqtt.blood) - MQTT 5 and 3.1.1 client library for Blood language.
- [nldate](https://github.com/JellyPork/blood-nldate) - Experimental library that finds dates, times and ranges in English and Spanish text.
- [Notation Durable](https://github.com/notationlabs/durable) - Durable workflow execution backed by bsqlite.
- [Octet](https://github.com/SilentBless/octet) - Generates a zero-copy reader and a writer that fills in lengths and checksums from one binary layout.
- [opendrive_xml](https://github.com/Ftoy99/opendrive_xml) - Work with ASAM OpenDRIVE maps: read .xodr, follow its roads, and build lanes with links, road edges, signs, lights and parking places.
- [osm_xml](https://github.com/Ftoy99/osm_xml) - Work with OpenStreetMap data: read .osm and .osm.pbf, find places, measure areas, plan routes, and get roads with lanes, speeds and signs.
- [Oxy](https://github.com/mysbryce/oxy) - Lightweight, cross-platform desktop application framework built with Blood.
- [partial_json](https://github.com/satyakwok/partial_json) - Experimental library that reads JSON while it is still arriving, one chunk at a time.
- [Phonehome](https://github.com/ebastos/phonehome) - Four independent VoIP packages for parsing SIP messages, extracting PCMU destinations from SDP, framing RTP packets, and converting G.711 audio samples.
- [Plasma](https://github.com/hlix-ai/plasma) - FastAPI-inspired web framework written natively in Blood.
- [procnet](https://github.com/ebastos/blood-procnet) - Process and TCP socket introspection for macOS (libproc) and Linux (/proc), in the spirit of gopsutil.
- [progress_bar](https://github.com/satyakwok/progress_bar) - Experimental library for progress bars and spinners in the terminal.
- [Rubro](https://github.com/caionunespn/rubro) - Early alpha UI components for Blood Native apps, copied into the app as source files by a command.
- [SANG](https://github.com/96Ems/SANG) - Game engine library for 2.5D and 3D games written in Blood, with deterministic fixed-timestep simulation, glTF loading and GPU rendering.
- [Sanguicord](https://github.com/orkuhh/sanguicord) - Modular Discord API v10 library for Blood with typed events, native transport, and interactive offline docs.
- [Sera](https://github.com/m-srk/sera) - Serialization library that reads and writes one Blood type as JSON, TOML, YAML, MessagePack or CBOR.
- [serum](https://github.com/rishabhx29/serumui) - Copy-paste UI component library and registry for the Blood programming language.
- [socketio](https://github.com/JellyPork/blood-socketio) - Experimental Socket.IO server and client for Blood, tested against the official JavaScript packages.
- [Spatter](https://github.com/rvcas/spatter) - A Drizzle-like type-safe SQL query builder for Blood.
- [Standard Library](https://github.com/anomalyco/blood/blob/dev/std/README.md) - Core standard library source and layout for collections, text, math, compression, host services, concurrency, runtime, and testing.
- [telegram-bot.blood](https://github.com/distortriver/telegram-bot.blood) - Telegram Bot API client generated from the official API description, on Blood's unaudited TLS.
- [tensorblood](https://github.com/KhalidAlnujaidi/tensorblood) - Pre-alpha deep learning library written in Blood (v0.1.0) with CPU-only VAE and MHA kernels, a zero-FFI pure core, and an opt-in Accelerate adapter.
- [ThreeBlood](https://github.com/ThreeNativeHQ/threeblood) - Early port of the Three.js r188 API to Blood on WebGPU, for browser WebAssembly and native Linux apps.
- [Thrombin](https://github.com/elcoosp/thrombin) - Error-handling library for Blood with derive-generated diagnostics, an erased report type, and terminal, JSON and CI renderers.
- [tofu](https://github.com/immannino/tofu) - Database-agnostic SQL schema migration library, CLI runner, offline linter, and zero-FS Blood embedder (goose blood tofu).
- [trabecule](https://github.com/elcoosp/trabecule) - Reference approximate-nearest-neighbour index library for Blood: HNSW, IVF, product quantization, OPQ and snapshot storage.
- [typeo](https://github.com/usman1100/typeo) - Typed MongoDB object-document mapper for Blood that checks fields, value types and IDs in queries at compile time, for test data only while Blood and its TLS are pre-production.
- [UI Package](https://github.com/anomalyco/blood/blob/dev/pkg/ui/README.md) - Native GPU UI library with layout, text, controls, accessibility, animation, desktop, mobile, and browser hosts.
- [Vein (HTTP framework)](https://github.com/psnwd/vein) - HTTP framework for Blood with typed routing, middleware, streaming, SSE and WebSockets.
- [VeinDB](https://github.com/bubbis-poncho/veindb) - An embedded multi-model database written in Blood with SQL, Cypher, full-text search, and vector indexing.
- [Vespera Game Engine](https://github.com/sijanstu/vespera-engine) - A dual-core game engine for Blood: deterministic simulation compiled to WebAssembly with a WebGL2 renderer.
- [workers-blood](https://github.com/slovakian/workers-blood) - Cloudflare Workers SDK, WIT RPC code generator, and Wasm build CLI rewritten from workers-rs in Blood.

## Editor & IDE

- [Editor Support](https://github.com/anomalyco/blood/blob/dev/editors/README.md) - Official index of Blood syntax grammars and editor integrations for TextMate-compatible editors, Zed, Neovim, and Tree-sitter.
- [ij-blood](https://github.com/jonnyzzz/ij-blood) - Blood language support for IntelliJ IDEA, Android Studio and other IntelliJ-based IDEs, with highlighting, completion, rename and compiler errors.
- [Lancet](https://github.com/blazee5/lancet) - Code editor for macOS on Apple Silicon written in Blood, with a piece-table buffer for very large files, multiple cursors, and support for VS Code themes and keybindings (first version).
- [Tree-sitter Grammar Mirror](https://github.com/anomalyco/tree-sitter-blood) - Generated parser mirror used by editor integrations that need a directly compilable Tree-sitter grammar.

- [vein.code](https://github.com/californiaAlmonds/vein-code) - Lightweight agentic IDE being built in Blood (v0.1 in development; native ui, approval-first agent).

## Command-Line Tools

- [bawk](https://github.com/anomalyco/blood/blob/dev/apps/bawk2/README.md) - POSIX awk interpreter written in Blood, with source, build steps, and tests.
- [bdu](https://github.com/anomalyco/blood/blob/dev/apps/bdu/README.md) - Interactive and scriptable disk-usage analyzer with install options, a flag reference, and ncdu import and export.
- [bdupes](https://github.com/gonzalogjuka/bdupes) - Read-only finder of files with the same content on Windows, with a ready-made executable and build steps.
- [bfd](https://github.com/anomalyco/blood/blob/dev/apps/bfd/README.md) - fd-compatible file finder with build steps, a flag reference, and documented differences from fd.
- [bfff](https://github.com/ManzoliW/bfff) - Fuzzy file finder and plain-text grep for Linux, a port of the search core of fff, with documented scope limits and a verification script that compares its output with the original.
- [bffmpeg](https://github.com/ChargingTrex/bffmpeg) - Pure-Blood zero-FFI media CLI and library for WAV/PCM audio, ISO BMFF/MP4 probing and PCM muxing, and image filtering.
- [bgit](https://github.com/AzrielTheHellrazor/bgit) - Minimal 3-panel Git TUI written in Blood using pkg/tui, with status, commits, colorized diffs, staging, and a commit modal.
- [bgrep](https://github.com/anomalyco/blood/blob/dev/apps/bgrep/README.md) - ripgrep-compatible code searcher with install options, a flag reference, and documented limits.
- [bgzip](https://github.com/ChargingTrex/bgzip) - Pure-Blood zero-FFI RFC 1952 gzip and RFC 1951 DEFLATE/INFLATE library and drop-in CLI with GNU gzip interoperability.
- [bigjson](https://github.com/blazee5/bigjson) - Terminal JSON viewer for files larger than memory, with a foldable tree, text search, and path copying, tested on macOS.
- [biopsy](https://github.com/AhmetSIRIM/biopsy) - Inspector for Android APK files with the commands and output of Google's apkanalyzer.
- [bjq](https://github.com/anomalyco/blood/blob/dev/apps/bjq/README.md) - jq-compatible JSON processor with documented limits, differences from jq, and conformance and benchmark commands.
- [bleedability](https://github.com/v2nt/bleedability) - Extracts the main article from an HTML page as Markdown, text, HTML or JSON, ported from Mozilla Readability.
- [blood-dav](https://github.com/blood-labs/blood-dav) - Experimental WebDAV server written in Blood for testing sync clients with files on disk or in memory.
- [blood-route](https://github.com/lestercrafton/blood-route) - Offline Blood CLI that checks whether an agent can reuse a reviewed intent label or needs more evidence, a model or human review.
- [blood-scanner](https://github.com/hashgraph-online/blood-scanner) - Static security scanner and trust-scoring CLI for Blood projects, written in Blood itself.
- [blood-search](https://github.com/lkukec22/blood-search) - A fast web search tool for developers and AI agents written in Blood, usable as a CLI, an MCP server or a SearXNG-compatible HTTP server, with no API keys.
- [blood-traces](https://github.com/AgnostAI/blood-traces) - OpenTelemetry trace server and CLI written in Blood that stores agent spans in a single SQLite file and answers questions about them through SQL, a web UI, or an MCP server.
- [BloodBridge](https://github.com/WumboLabs/bloodbridge) - Blood-written CLI generating C shims and Python/Go bindings for trusted Blood compiler-generated headers and native libraries.
- [BloodDesk](https://github.com/Dafenxz0/blooddesk) - Lightweight remote desktop host, relay server, and CLI written in Blood with C11 platform layers for Windows and Linux, an embedded browser viewer, a pure-Java Android client, and optional WebRTC streaming.
- [bloodfetch](https://github.com/mortezaom/bloodfetch) - System information tool for Windows, macOS, and Linux that prints OS, hardware, and disk details beside the system's logo, with install scripts and build steps.
- [bloodkit](https://github.com/ilyasakin/bloodkit) - Virtual Bash shell and in-memory VFS in pure Blood with a native CLI, C ABI, zero-import WebAssembly build, and npm, PyPI, NuGet, and Homebrew packages.
- [bloodmotion](https://github.com/bikinmotion/bloodmotion) - Renders HyperFrames-style HTML, CSS, SVG, canvas and GSAP pages to MP4, WebM, MOV or GIF without a browser, using its own HTML and CSS engine written in Blood.
- [bloodpdf](https://github.com/ilyasakin/bloodpdf) - Pure-Blood HTML5 and CSS3 Paged Media to PDF 1.7 engine with TrueType UTF-8 subsetting, inline SVG, native CLI, zero-import WebAssembly build, and npm, PyPI, NuGet, and Homebrew packages.
- [bloodreq](https://github.com/sn41lz/bloodreq) - Native HTTP/REST/GraphQL client, .http and Postman v2.1 collection runner, concurrent load tester, and embedded local Web UI written in Blood.
- [bloodscent](https://github.com/sergeakeen/bloodscent) - Offline full-text search for PDF, Office, email and text files with its own index, as a command line for Linux and Windows, a Windows app, and an MCP server, built from source.
- [BloodShell](https://github.com/0x7C2f/bloodshell) - Terminal emulator for Wayland on Linux written in Blood with GPU rendering through wgpu-native.
- [Bloody](https://github.com/Fred-grais/bloody) - Interactive console for Blood projects that compiles and runs each typed line with the project's own code in reach.
- [bloodyframes](https://github.com/tuancookiez-hub/bloodyframes) - Makes videos from code, with a preview, an editor in the browser, and MP4 export, written in Blood.
- [bloodywasm-optimizer](https://github.com/ilyasakin/bloodywasm-optimizer) - Pure-Blood WebAssembly binary optimizer with a wasm-opt-compatible native CLI, self-hosting zero-import WebAssembly build, and npm, PyPI, NuGet, and Homebrew packages.
- [boapi](https://github.com/immannino/boapi) - Spec-first OpenAPI 3.0 and 3.1 to Blood generator producing JSON models, `@derive(http.Api)` servers, typed SDK clients, and breaking-change diffs.
- [bouze](https://github.com/sebastienros/bouze) - Parallel static site generator written in pure Blood with YAML workflows, Liquid templates, Markdown diagrams and MathML, MiniSearch indexing, link checks, and a built-in HTTP server.
- [bpcap](https://github.com/sn41lz/bpcap) - Zero-dependency `.pcap` and `.pcapng` streaming network packet analyzer, automated triage CLI, and MCP server written in Blood.
- [bpdf](https://github.com/sn41lz/bpdf) - Zero-dependency PDF-to-Markdown, plain-text, metadata, full-text search CLI and MCP server written in Blood.
- [bport](https://github.com/gonzalogjuka/bport) - Shows which program is using a port on Windows and closes it after asking, with a ready-made executable and build steps.
- [bshrink](https://github.com/gonzalogjuka/bshrink) - Makes a folder of JPEG photos take less space on Windows without changing the originals, with a ready-made executable and build steps.
- [bsqlc](https://github.com/immannino/bsqlc) - Deterministic SQL-to-Blood code generator and static query vet tool for PostgreSQL, MySQL, and SQLite schemas.
- [btree](https://github.com/ishaan-jindal/btree) - A tree(1) rewrite in pure Blood.
- [bwatch](https://github.com/AzrielTheHellrazor/bwatch) - Cross-platform file watcher and command runner written in Blood on top of pkg/watch, with extension filtering, debounce, and gitignore support.
- [bwho](https://github.com/gonzalogjuka/bwho) - Shows which program is using a file or folder on Windows and closes it after asking, with a ready-made executable and build steps.
- [ccsync](https://github.com/aoprisan/ccsync/tree/main/blood) - Claude Code sync and backup CLI written in Blood, with git sync, encrypted archives, profiles, and a TUI.
- [Cyclops](https://github.com/jimnguyendev/cyclops) - Headless browser for AI agents that runs and verifies action plans, with layout and painting in Blood and JavaScript execution in V8.
- [Fibril](https://github.com/phren0logy/blood-fibril) - Local tag catalogue and search tool for organizing files, links and drafts across applications.
- [garrote](https://github.com/hu553in/garrote) - Blood command-line tool that stops processes by name, port or process ID with configurable signal escalation.
- [harun](https://github.com/ahmethacibalgil/harun) - Replays requests copied from browser DevTools as cURL with the TLS, HTTP/2 and HTTP/3 fingerprint of that browser, for macOS and Linux.
- [hematoma](https://github.com/AhmetSIRIM/hematoma) - Finds memory leaks in Android heap dumps.
- [hemodiff](https://github.com/nateships/hemodiff) - Diff tool with a CLI and a GUI for macOS and Linux that compares text, folders, images, PDFs and SQLite files.
- [hemogram](https://github.com/lucianfialho/hemogram) - Draws a subset of Mermaid-syntax flowcharts as SVG, from the command line or as WebAssembly in the browser.
- [Iceblood](https://github.com/nicosuave/iceblood) - Analytical SQL query engine for Apache Iceberg tables on object storage, written in Blood.
- [llms-lint](https://github.com/xsa-dev/llms-lint) - Offline CLI written in Blood that checks documentation for stale paths, flags and symbols, detects repeated paragraphs and estimates token usage.
- [Marrow](https://github.com/phren0logy/blood-marrow) - Keyboard-first Linux scratchpad for capturing text, resuming edits and saving drafts to a local inbox.
- [Model Router for Blood](https://github.com/Vyeche/ModelRouter/tree/main/blood) - Experimental Blood MCP server that lets an AI app send text jobs to ModelRouter's queue for local models, without a way to send them to the cloud.
- [Mumbles Ask](https://github.com/Vyeche/Mumbles/tree/main/agents/blood) - Experimental command-line tool and MCP server that lets AI agents ask a person one short question, answered by voice on Linux with Mumbles and a Ulanzi Vibe Key.
- [ninelives-away](https://github.com/Vyeche/NineLives/blob/main/tools/away/README.md) - Read-only report of which kitty terminal tabs finished, failed, or waited for you while you were away, with build steps and tests.
- [pagola](https://github.com/maulanashalihin/pagola-pdf) - Native Blood CLI that renders HTML templates filled with JSON data into print-ready PDFs through blood-browser, with 14 templates and design playbooks.
- [Plasmin](https://github.com/ebastos/plasmin) - BitTorrent client with a CLI, background daemon, browser UI, Mainline DHT, and a qBittorrent-compatible Web API v2, written in Blood.
- [runut](https://github.com/satyakwok/runut) - Finds failed requests in JSON and logfmt logs and groups them by the first problem seen.
- [switcher](https://github.com/theoryzhenkov/repo.switcher) - Keyboard-driven floating switcher for Zellij sessions, windows, projects, and apps on macOS, built on Ghostty and AeroSpace.
- [Switchyard](https://github.com/aadct/switchyard) - Loopback TCP/HTTP chaos proxy written in Blood 0.0.25 with a live railway-interlocking web panel (pre-alpha, local-dev only, no TLS).
- [tahlil](https://github.com/AhmetSIRIM/tahlil) - Checks the Blood version and the locked packages of a project against advisories published on GitHub, and shows what the packages may do.
- [Terminal Launcher MCP](https://github.com/Vyeche/TerminalLauncher/tree/main/tools/tl-mcp) - Experimental Blood MCP server that lists saved terminal sessions and opens them by name, which runs their configured commands and returns the launcher's own messages, not terminal output.
- [Urubu](https://github.com/ebastos/urubu) - Finds dead code, duplication, and complex functions in Blood projects and compares changes against a Git revision.
- [WikiD](https://github.com/t0dorakis/wikid) - Command-line tool for searching and linting repository Markdown decisions, experiments, and runbooks for coding agents.
- [zoxblood](https://github.com/isturiz/zoxblood) - Port of zoxide, the cd command that learns which directories you use, written in Blood and sharing zoxide's database.

## Examples & Demos

- [Bleedr](https://github.com/Dukko/bleedr) - Bleedr — Tinder-swipe RSS reader built in Blood Native for Miniflux, Karakeep, and an AI-agent reading taste MCP server.
- [Blood By Example](https://bloodbyexample.com/) - Blood by Example is a hands-on tutorial for the Blood programming language, using annotated example programs.
- [Blood Tank](https://github.com/CyrisXD/blood-tank) - Tilt-controlled fluid simulation for homebrew-enabled PS5 consoles, with physics, software rendering and sound written in Blood and a small C layer for the console's screen, controller and speakers.
- [blood-erp](https://github.com/JellyPork/blood-erp) - Experimental ERP on PostgreSQL with accounting, stock, sales, purchases and browser pages, which other repositories can extend with modules.
- [blooddoom](https://github.com/ilyasakin/blooddoom) - DOOM .wad engine written in pure Blood targeting native ANSI terminals and zero-import WebAssembly.
- [Bloodify](https://github.com/caionunespn/bloodify) - Music app written in Blood with Blood Native, next to the same app in React Native and measurements of both on one Android phone.
- [BloodMesh](https://github.com/saahiyo/BloodMesh) - Reconstructs photos one shape at a time in the browser using a Blood search engine compiled to WebAssembly.
- [Bloodopolis](https://github.com/SuarezPM/bloodopolis) - Port of the Micropolis city simulation to Blood and WebAssembly that runs 1,000 cities at once in a browser tab.
- [bloodquake](https://github.com/ilyasakin/bloodquake) - Quake 1 BSP29 and MDL software renderer and engine written in pure Blood targeting native ANSI terminals and zero-import WebAssembly.
- [Bloodstream Tower Defense](https://github.com/rickthegreatest/bloodstream) - Tower defense game for macOS set inside a human body, with its renderer, lettering and synthesised sound written in Blood.
- [BloodTV](https://github.com/isbkch/bloodtv) - IPTV player for macOS and Android TV powered by a shared Blood core, with M3U and Xtream Codes playlists and a TV guide.
- [BloodyNotch](https://github.com/kpostaagasi/bloodynotch) - macOS notch app written in Blood with an Objective-C bridge for music, calendar, files and volume that also puts windows away and brings them back at a chosen time.
- [Cuelight](https://github.com/Chinteyley/Cuelight) - Film studio for macOS written in Blood with an Objective-C and Metal host, where each film is a Blood program that the cue command draws, lights and scores.
- [EasyRacer Examples](https://github.com/anomalyco/blood/tree/dev/examples/easyracer) - Fifteen structured-concurrency scenarios implemented with Blood tasks, cancellation, and HTTP.
- [Everyday API Benchmark Apps](https://github.com/anomalyco/blood/blob/dev/bench/everyday/README.md) - Three offline-tested applications demonstrating ETL, a Todo backend, and webhook ingress with SQLite and HTTP.
- [Examples Index](https://github.com/anomalyco/blood/blob/dev/examples/README.md) - Curated index of starter programs, standalone examples, and benchmark applications with build instructions.
- [fondasi-blood-cf](https://github.com/maulanashalihin/fondasi-blood-cf) - Fullstack Blood app (auth, todos/notes, JSON API) compiled to WebAssembly and deployed on Cloudflare Workers with a Durable Object for DO SQLite storage.
- [Keshi](https://github.com/cloudyonthemic/keshi) - Push-to-talk dictation app for macOS written in Blood with a small Swift layer, using Apple's on-device speech recognition and language model.
- [KindleDrop](https://github.com/shekarsiri/kindledrop) - macOS app written in Blood with a C and Objective-C layer that browses, sends, converts, sorts and cleans up books on a Kindle Scribe connected by USB.
- [llama.blood](https://github.com/Heman10x-NGU/llama.blood) - Native Apple Silicon LLM inference engine in Blood and Apple Metal for running up to 16 local agents on one shared prompt.
- [Muoi](https://github.com/louishuyng/muoi) - Open-source keyboard launcher for macOS written in Blood, a small Raycast alternative for apps, files, clipboard, notes and extensions.
- [OpenShelf](https://github.com/Marusame00/OpenShelf) - Self-hosted media server rewritten entirely in Blood, serving files byte-for-byte over HTTP with Range seeking, per-folder sort memory, a web UI and DLNA discovery.
- [SpatterShot](https://github.com/ahmethacibalgil/spattershot) - Screenshot tool for macOS, Windows and Linux that finds sensitive text with on-device OCR and redacts it, written mostly in Blood with native platform bridges.
- [Starter Examples](https://github.com/anomalyco/blood/tree/dev/skills/blood/examples) - Checked small programs covering output, CLI parsing, I/O, maps, sorting, typed failures, derives, structs, and generics.
- [Traylit](https://github.com/PranshuBasak/Traylit) - Windows tray utility written in Blood with tools for images, video, audio, text, and files.
- [Vein](https://github.com/goamaan/Vein) - Native macOS file manager written in Blood with split panes, visual disk usage maps and undo history that survives a restart.
- [Vein for Windows](https://github.com/TryWorld2026/vein) - Windows disk-space visualizer and cleanup tool written in Blood, ported from Leech.
- [Zipper B](https://github.com/maulanashalihin/zipperb) - Preview-first macOS archive utility written in Blood, with native ZIP/TAR/GZ support, bsdtar fallback for RAR/7Z, and a headless CLI companion.

## Benchmarks & Verification

- [Blood Benchmarks](https://github.com/anomalyco/blood-benchmarks) - Standalone reproducible benchmark repository comparing Blood with Rust, C, C++, Go, Zig, and Rattle, including losses and noise disclosures.
- [Blood ML Lab](https://github.com/AmiraliFirouzi/BLOOD-ML-LAB) - Implements machine learning algorithms from scratch in pure Blood, with tests, plots, and reproducible benchmarks against C, Python, and NumPy.
- [Blood Oath](https://github.com/komplexkonjugat/blood-oath) - Formal contract verifier and zero-dependency dependent-type proof kernel written in Blood that proves linked BIR functions or refutes broken ones with concrete counterexamples, with an independent Lean 4 and nanoda certified core.
- [blood-ai-bench](https://github.com/Mohammed-Darrige/blood-ai-bench) - Parity-verified Blood 0.0.26 versus Rust (`x86-64-v3`) and Python (NumPy, HuggingFace `tokenizers`) benchmark on hybrid search (BM25 + 384d cosine + RRF) and byte-level BPE, with P-core pinning, incremental check timings, and freestanding WASM size measurements.
- [blood-cassette](https://github.com/lestercrafton/blood-cassette) - Deterministic AI agent eval, linear-type cassette replay, RFC 8785 JCS canonicalization, and 5-class fault-injection harness in Blood (v0.2.0, pre-alpha, tested on Blood `0.0.21`).
- [crap4blood](https://github.com/tomiwu/crap4blood) - CRAP score tool that combines `blood map` cyclomatic complexity with LCOV line coverage for each function of a Blood project (pre-alpha, tested on Blood `0.0.25`).
- [fast-anything-blood](https://github.com/ChargingTrex/fast-anything-blood) - Agent skill and interleaved benchmarking harness for profiling Blood workloads and porting CPU-bound hotspots to verified Blood cdylib or wasm32 modules (Blood 0.0.26, pre-alpha).
- [palimpsest](https://github.com/sn41lz/palimpsest) - Benchmark for continual learning in Blood that compares verification methods for integer neural network updates.
- [QR2953](https://github.com/aadct/qr2953) - Reproducible freestanding WebAssembly size and speed benchmark comparing Blood 0.0.25, Rust, and Zig against the 2,953-byte QR v40-L limit.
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

## Registry & Catalog Data

Search the registry by task, compare scan results and save projects. Sign in to upvote a project, post a review or join its discussion.

| Where | What it is for |
| --- | --- |
| [HOL Blood registry](https://hol.org/blood-lang?utm_source=github&utm_medium=readme&utm_campaign=blood&utm_content=catalog_data) | Search and filter Blood resources in the browser. |
| This README | The human-readable source catalog. Edit entries here. |
| [`blood.json`](blood.json) | The generated machine-readable index for registry and automation consumers. |
| [`blood-resource.json` manifest](docs/resource-manifest.md) | Reusable metadata that resource authors can publish in their own repositories. |

A new entry shows up in the HOL registry within a few minutes of its merge. A listing in either place is not a security audit or an endorsement of production readiness.

## Claim Your Listing

If you maintain a listed project, you can claim its page on HOL. It is free.

1. Open the [claim page](https://hol.org/guard/blood?claim=&utm_source=github&utm_medium=readme&utm_campaign=blood&utm_content=claim_section) and enter your repository.
2. Sign in with GitHub so HOL can check your access. Admins and maintainers are verified at once. People with write access or merged pull requests go to a manual review.
3. Manage it from [your Blood projects](https://hol.org/guard/blood?utm_source=github&utm_medium=readme&utm_campaign=blood&utm_content=claim_section): add images and editors, launch it, write a post and see visitor numbers.

You can claim while the pull request that adds your project is still open. The claim becomes active when it is merged, and a comment then links to the claim page.

A claim shows who maintains the project. It is not a review of the code, and an unclaimed listing is never marked down. Do not add claims to `blood-resource.json` or `blood.json`.

## Scans and Scores

HOL runs [Blood Scanner](https://github.com/hashgraph-online/blood-scanner) nightly on the GitHub projects in this list. It reads the source without running the project.

**Reading a report.** In the [HOL Blood registry](#registry--catalog-data), select **Scanned**, choose a project from this list and follow its score to the full report. Check the commit against the version you plan to use. Read the findings and what the code can reach, then compare earlier scans to see what changed.

The score from 0 to 100 describes one scan. Even a perfect score cannot establish that a project is safe. The star rating comes from reader reviews and does not affect the scan.

**Add the badge.** The trust page of your project has a badge ready to copy. It follows the newest scan and looks like this, where `YOUR-LISTING` is the last part of your listing's address:

```markdown
[![HOL Blood scan](https://img.shields.io/endpoint?url=https%3A%2F%2Fhol.org%2Fapi%2Fregistry%2Fbadges%2Fblood%2FYOUR-LISTING)](https://hol.org/registry/blood-lang/YOUR-LISTING/trust)
```

**Scan your own pull requests.** Copy the [workflow template](https://github.com/hashgraph-online/blood-scanner/blob/main/docs/templates/blood-scan.yml) to `.github/workflows/blood-scan.yml` in your repository. It needs no secret and only read access. It is optional for a listing.

The [scanner guide](SCANNER_GUIDE.md) explains the score, how to run the same scan on your computer and how to fix common findings.

## Contributing

Contributions are welcome. Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request. In short:

1. Add one line to the right section of this README, in alphabetical order: `- [Name](https://address) - One factual sentence.`
2. Open a pull request that changes only `README.md`. The checks run there and say what to fix.
3. Star this repository and [blood-scanner](https://github.com/hashgraph-online/blood-scanner), which checks each listed project. Every pull request author must do this before merge.

Working with a coding agent? Point it at the [`list-my-project` skill](.agents/skills/list-my-project/SKILL.md).

Authors with a public `blood-resource.json` manifest can link it in the pull request as additional machine-readable metadata.

The trusted automation publishes both the catalog contribution gate and the repository star requirement on the pull request head without executing pull-request code.

## Support This List

HOL maintains this list, its automation and the nightly scans. You can support that work with a monthly donation through [GitHub Sponsors](https://github.com/sponsors/hashgraph-online). Companies can also [become a sponsor](https://hol.org/advertise).

A donation does not add a project to the list, change its position or affect its scan score.

## License

This list and its validation automation are available under the [Apache License 2.0](LICENSE), matching the licensing pattern used by the sibling Awesome catalog infrastructure.

Blood itself is a separate project with its own license and terms. Linked resources remain the property of their respective owners. The Blood logo in `assets/blood.svg` and the droplet mark in `assets/awesome-blood-hol.png` come from the MIT-licensed [`anomalyco/blood`](https://github.com/anomalyco/blood) repository.
