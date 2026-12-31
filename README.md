<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# OSTF: Open Software Traceability Format

OSTF is a plain-text format that records why code exists. A repository declares its requirements, risks, threats, controls, design decisions and verifications as items with stable IDs, links them to the functions that implement them and the tests that verify them. Write each link once and follow it in either direction. Start at a function to understand its purpose, or at a revised requirement to find the safeguards, code and tests to revisit.

**Working draft 0.4 · 2026-12-31** · Reader `0.4.0` · Conformance suite 5

This draft adds optional [bidirectional review](draft/0.3/ostf.md#Annex-M). Existing `ostf: "0.3"` files work without migration. The `draft/0.3/` directory and schema URLs follow the **wire version**. The [1.0 release gate](draft/0.3/ostf.md#9-versioning) still requires an independently maintained second implementation and use by two organizations. This draft makes no certification claim.

## What it looks like

```yaml
ostf: "0.3"
items:
  - id: R-ADD
    text: Add two values.
    code: [math.go#Add]
    tests: [math_test.go#TestAdd]
```

`math.go#Add` implements `R-ADD` and `math_test.go#TestAdd` verifies it. Code can also link itself with a `// @req R-ADD` comment. When a change edits `Add`, `ostf check --base` lists the function beside the text of `R-ADD`, the test to run, and the last commits that changed each side; the pull request that shows them is where someone confirms that the two still match. A link says that the code serves the item, not that the test passed or the code is correct.

A changed definition fails nothing: `check` fails on errors and broken links, and what a change touches is information for the review. A passing check can still leave things unknown, among them a link to a symbol in a file of a language the reader does not bind, which is a warning, not an error, and an item that no code or test links, which is not an error either.

## Start in ten minutes

1. Next to your code, write `trace.yaml` with your first requirement and the function and test that carry it, as above. Go, TypeScript, JavaScript and Python are read; for other files, link the whole file.
2. Install the reference checker, which needs Python 3.12 or newer:

   ```sh
   pipx install git+https://github.com/ostf-spec/ostf@v0.4.0
   ostf --version
   ```

3. Run `ostf check`. It reports any error, such as an unknown ID or a function that does not exist, and counts your items and links; `ostf check --base main` also lists what your branch changed and the items each change serves.
4. Paste the [agent paragraph](draft/0.3/fixtures/agent-paragraph.txt) into your `AGENTS.md`, replacing each `<tool>` with `ostf`, and after it your policy for agents, or the [recommended one](draft/0.3/fixtures/agent-policy.txt). The paragraph asks coding agents to run `ostf check --base` before they finish and to name in their summary the items it lists, so the pull request carries the items it listed and what the agent said of each; the check lists what each changed definition the reader binds serves.
5. Check every push and pull request with `.github/workflows/ostf.yml`; the action fails on an error or a broken link, prints in a pull request's log what the change touches, which never fails it, and uploads the findings to code scanning:

   ```yaml
   name: OSTF
   on: [push, pull_request]
   permissions:
     contents: read
     security-events: write
   jobs:
     check:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v5
         - uses: ostf-spec/ostf@v0.4.0
   ```

6. Optionally, check before each commit with [pre-commit](https://pre-commit.com):

   ```yaml
   repos:
     - repo: https://github.com/ostf-spec/ostf
       rev: v0.4.0
       hooks:
         - id: ostf-check
   ```

`ostf context FILE#FUNCTION` shows why a function exists, what it controls and which tests verify it. Requirements kept in Doorstop or StrictDoc can be [converted](draft/0.3/tools/README.md). For production use, pin the action and hook to a reviewed commit.

## Review in both directions

With the reference reader, try the [PDF asset example](draft/0.3/fixtures/export/):

```sh
cd draft/0.3/fixtures/export
ostf review R-PDF
ostf review report.py#resolve_asset
ostf review --base HEAD
```

The first two queries connect the handbook clause to a local control, its threat, both functions, two tests and a manual inspection. The last compares the checkout to HEAD. Change the clause’s revision in `trace.yaml` to see it work without touching code. With no changes there are no starting items.

Use `context` for a direct explanation and `check --base` for validation and direct impact. [Annex M](draft/0.3/ostf.md#Annex-M) adds `review` as a separate option. It follows recorded links within one root. From the asset resolver it finds the governing clause, the control, the threat and the manual inspection. A test listed for review still needs to run.

For a comparison, `causes` in JSON explains each starting ID. A revision-only edit gives `{"R-PDF": {"fields": ["revision"]}}`. A code edit names the changed anchor. A change of external owner, effective kind or risk relevance also starts a review. Both views use local files. If Git lacks the required objects, use a complete local checkout or pass `--base-tree DIR` with the original root directory.

## Read the draft

| Document | Purpose |
| --- | --- |
| [Specification](draft/0.3/ostf.md) | The format in 26 numbered requirements, the Go, TypeScript and Python annexes and the diagnostics, and optional annexes for derived links, SARIF output, the command profile for coding agents, context rendering and results for an index |
| [Schemas](draft/0.3/schema/) and [derived-link grammar](draft/0.3/trace-derived.abnf) | JSON Schema 2020-12 for trace, profile, result and review files, and ABNF for `trace.derived`, the file of the optional Annex E |
| [Example](draft/0.3/example/README.md) | A refund limit that controls a risk, a payment retry owned by an issue tracker, and an encryption rule carried by an infrastructure file and verified by a review, with derived links and the expected tool output |
| [Fixtures](draft/0.3/fixtures/README.md) | Files that pin the specification's examples and its size budget |
| [Reader and cases](draft/0.3/conformance/README.md) | The reference reader, installed as `ostf`, with `check`, `context`, `review` and hand-written cases, conformance suite version 5 |
| [Converters](draft/0.3/tools/README.md) | Doorstop to OSTF and back, and StrictDoc to OSTF, with what each loses |

The trials and the records behind this draft are under [project/](project/).

Schemas use the `https://ostf.dev/draft/0.3/` identifier namespace and resolve from this repository; validation never fetches them. The Python reader and zztrace previously passed suite version 2. The new Annex M cases still need a second implementation.

## Run the checks

With Python 3.12 or newer and Go 1.27.2, from the repository root:

```sh
python3 draft/0.3/conformance/run.py
python3 -m unittest discover -s draft/0.3/fixtures/export
go test ./...
(cd draft/0.3/example && go test ./...)
```

The Python script creates an ignored virtual environment, installs hash-pinned dependencies and runs the reader against the span vectors, the example's expected output, the fixtures and the cases, then checks the converters on their samples. `go test ./...` validates the examples and expected outputs against the schemas and checks the specification's size budget.

## Participate

Review the [specification](draft/0.3/ostf.md) and try the example with another implementation. Use the [contribution guide](CONTRIBUTING.md) and [issue templates](https://github.com/ostf-spec/ostf/issues/new/choose) for feedback; [draft governance](GOVERNANCE.md) explains how changes are decided. The draft remains 0.x until the [release gate](draft/0.3/ostf.md#9-versioning) is met. `ostf.dev` is reserved for the standard; this repository is the draft's public home. A preliminary trademark search remains separate work; publication is not a claim of name clearance.

For a vulnerability, use the [private security reporting path](SECURITY.md). Community participation follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

Specification prose is [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Schemas, grammar, fixtures and executable tools are [Apache 2.0](LICENSE-APACHE-2.0.txt). The [file-level license map](LICENSE.md) gives the exact split. Publication does not imply trademark registration or standards-body endorsement.
