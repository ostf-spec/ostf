<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# OSTF reader 0.4.0 and suite 5

[reader.py](reader.py) reads wire 0.3: an Analyzer for Go, TypeScript, JavaScript and Python (Annexes A, B and C) with the `check` and `context` commands of [Annex F](../ostf.md#Annex-F), `impact` for `check --base` (Annex D.3) and SARIF output (Annex H). It also implements [bidirectional review](../ostf.md#Annex-M). It is independent code; it does not import the second reader, zztrace, or touch the network, and the reader itself starts no subprocess: only the command line runs Git's plumbing commands, for `--base REV` without `--base-tree` to read REV, and for `context` and `check --base` to read change information (Annex F.3). It reads Python with CPython's own tokenizer and parser, and Go, TypeScript and JavaScript with tree-sitter. It is a development probe, not a hardened service: Go syntax comes from tree-sitter-go plus UTF-8 and escape checks, so some files the Go compiler rejects still parse, and reads are not protected against a tree that changes during a run.

**Claim (OSTF-163).** An Analyzer for Annexes A, B and C, of working draft 0.4 of 2026-12-31, wire version 0.3 and the schema identifiers under `https://ostf.dev/draft/0.3/`, that passes suite version 5, `suite.sha256` `f48cda9107fd30ab03ceb8cd50fbfe8e84bfc4b92335d2374329cad87eadf921`; and, as separate claims, Annexes E, F, H, I and M.

From the repository root, with Python 3.12 or newer:

```sh
python3 draft/0.3/conformance/run.py
```

The script creates an ignored `.venv/` at the repository root, installs the exact versions and release hashes in [requirements.txt](requirements.txt), fetches the OASIS SARIF 2.1.0 schema into `.venv/` and checks its SHA-256, then runs [check.py](check.py). It needs PyPI and docs.oasis-open.org, or a prepared `.venv/`, on first run. To use the reader directly:

```sh
cd draft/0.3/example
../../../.venv/bin/python ../conformance/reader.py check
../../../.venv/bin/python ../conformance/reader.py context refund.go#CheckRefundLimit
../../../.venv/bin/python ../conformance/reader.py review N-REFUNDS
../../../.venv/bin/python ../conformance/reader.py check --format sarif
```

`check --base REV` and `review --base REV` read the base view from Git's local objects. Both commands disable lazy fetching. An unavailable revision or a missing object needed for comparison gives exit 2. A readable revision without this root gives an empty base (D.3). A missing unrelated asset can be left unread. An unreadable directory in either local view is a read failure. `context` and `check --base` read F.3 history from the first-parent history of `HEAD` and omit change information outside a Git checkout. Compare the example against its last commit with the following command.

```sh
cd draft/0.3/example
../../../.venv/bin/python ../conformance/reader.py check --base HEAD
```

Outside a Git checkout, the added option `--base-tree DIR` (Annex F.5) supplies the base view instead: DIR is the directory that holds this root in a checkout of REV, and REV is then only the label in `impact.base` or the review’s `base`. For a root at the top level of a repository, DIR is the checkout itself. A DIR without `trace.yaml` is a base with an empty graph, so adopting OSTF lists every item and link as added; a DIR that does not exist exits 2, so a mistyped path cannot pass for an adoption.

Use `review TARGET` for one item, alias, file or symbol and `review --base REV` for a change. Comparisons use both graphs without walking commit history. The text names the changes, then shows changed or removed historical rows followed by the current selection. In JSON, `causes` maps each starting ID to its changes, and `before` and `current` hold separate selections. A changed function body can leave the graph unchanged. Look in `causes` for the anchor or run `check --base REV` to see every changed definition. Review items show their effective `kind` under the profile. Read numeric attributes with a decimal-aware JSON parser when precision matters. Validate `review.schema.json` with `trace.schema.json` and `result.schema.json` available locally. See the [example](../fixtures/export/) and [measurement plan](../../../project/plan-bidirectional.md).

The reader adds one code of its own, outside Annex D as OSTF-151 allows: `ostf-reader.UNLINKED`, an info that counts the statements, other than obsolete ones, that no link targets, and names the first ten. `check` reports broken links, not whether statements are covered, so without it a requirement with no code, test or verification passes in silence; whether it must be covered is a policy for the team or a tool on top. The info never fails `check`, and the cases compare Annex D codes only. When `context` is given a path that does not resolve, its hint names the covered files whose paths end with that path, spelled from the working directory, which is where Annex F.3 reads TARGET from:

```sh
cd draft/0.3/example/deploy
../../../../.venv/bin/python ../../conformance/reader.py context deploy/database.tf
# error BROKEN_LINK deploy/database.tf: deploy/database.tf does not resolve (paths are relative to the working directory: try database.tf)
```

[check.py](check.py) runs:

| Check | What it pins |
| --- | --- |
| [vectors/](vectors/) | The span vectors of Annexes A, B and C: every definition of each source by full symbol and span text, and the definitions each symbol binds to, or no parse |
| [example/expected/](../example/expected/) | `check` and `context` JSON and the Annex G text, byte for byte |
| [fixtures/minimal/](../fixtures/minimal/) | Two links and no diagnostics |
| [cases.json](cases.json) | Small trees with hand-written expected codes, the files and subjects of a code's diagnostics, links with attributes and origins, corroboration by link identity, risk relevance, context selections and Annex G text; a file that a case names in `padTo` is extended with line feeds to that size in bytes, so that a case at the size limit need not carry it; its schema cases run in [fixtures_test.go](../fixtures_test.go) |
| `impacts` in cases.json | A base view and an evaluated view with the expected `impact`, and the evaluated view's codes, read after the impact so it cannot add a diagnostic; [fixtures_test.go](../fixtures_test.go) checks each expected `impact` against the result schema |
| `reviews` in cases.json | Causes, starting IDs, items, links, bound tests and diagnostics in Annex M. Cases with `full` compare complete results except diagnostic messages, hints and implementation-specific codes. The PDF asset fixture checks all seven entry points against one full expected result, and a deep chain checks both directions. |
| `histories` in cases.json | A scripted Git history, built with Git's plumbing, a merge and a shallow clone among them, run through the command line; every commit identifier in the output, whole or cut to 12 characters, is replaced by its commit's subject before the change information and the Annex G text are compared, so a case holds whatever object format, names and dates Git uses |
| `sarif` in cases.json | Rules, levels, locations and messages of each diagnostic; every SARIF log the suite produces is also validated against the OASIS SARIF 2.1.0 schema |
| Annex D.3 example | The edit that D.3 describes, applied to the example, yields the JSON printed in the specification |
| Coverage | Annex E reproduces [trace-derived.abnf](../trace-derived.abnf), the cases that use [profiles/security.yaml](../profiles/security.yaml) carry it byte for byte, and every requirement and Annex D code has a case or a reason in `notCovered` |
| The command line | Exit codes 0, 1 and 2, offline Git reads including partial clones, root selection from TARGET, TARGET kept as given, the hint for a path given from another directory, text `check` counting items and links, and on an edited copy of the example `check --base`, which lists the change and passes, and `--format sarif` |

[generate_tree.py](generate_tree.py) writes the deterministic 10 000-file tree on which both implementations time `check`: `python3 generate_tree.py DIR`.

Each case names the requirements it exercises. Expectations were written from the specification text, not copied from the reader's output; a changed expectation needs a specification reason. The Go tests also check that the schemas accept every file of a case the reader accepts. Not yet covered: Consumer expectations. The SARIF schema is fetched rather than kept here, since it is OASIS's.

## Suite version

The suite is suite version 5, which `suite.version` in [cases.json](cases.json) records and a claim cites (OSTF-163): the cases, the span vectors, the example's expected outputs and the checks of check.py. Any case or expectation added, removed or changed, in cases.json, a span vector, an expected output of the example or a check of check.py, gives the suite the next version, and this file records what each version changed. `suite.sha256` is a digest of cases.json without that entry, the span vectors, the example outputs and `fixtures/export/review.json`, and check.py fails when they change and the digest does not, so no such change ships without a decision on the version. A claim cites `suite.sha256` beside the version. check.py fails when the claim above cites another digest.

Version 1 is the suite of working draft 0.3 of 2026-10-26. Version 2 settles three questions that the text had left open, each with cases that change no earlier expectation, and makes a corroboration name the views it was observed in. The value types of OSTF-114 are `string`, `number`, `boolean` and `list`; `string` takes line breaks, so there is no separate `text`, and only `string` and `list` declare allowed values: `attribute-value-types`, `attribute-allowed-values`, `attribute-type-text-rejected`, `attribute-number-values-rejected` and three schema cases. The subject of an unbound tag's diagnostic is the tag from `@req`, without its comment marker, in Go, TypeScript and Python: `tag-unbound-subject`; and `*/` closes only a block comment, so in a `//` or `#` comment it is a name that resolves to nothing: `tag-closing-delimiter-in-line-comment`. The subject of a diagnostic on a source entry is its alias, and on a profile the name of its type or link entry, or else the key that is not defined (Annex D.2): `source-entry-subject-unknown-key`, `source-entry-subject-alias`, `source-entry-subject-url`, `source-entry-subject-root`, `profile-key-subject-undefined`, `profile-key-subject-type-entry`, `profile-key-subject-link-entry` and `root-key-subject-undefined`. The expectation `diagnosticSubjects` compares the subjects of a code's diagnostics, as `diagnosticFiles` compares their files. A `corroborated` link carries `observedIn`, the views of the `trace.derived` lines that cover it, and Annex G renders it as `(corroborated in VIEW)`, each view as Annex E.2 writes it, so the example's expected outputs, `derived-corroboration`, `derived-invalid-lines`, `context-corroboration-of-item` and `context-corroboration-of-anchor` change, `derived-observed-in`, `derived-observed-in-escaped`, `context-corroboration-views`, `context-corroboration-view-line-break`, `context-corroboration-view-comma` and three schema cases are added, and a case's `observedIn` expectation sits beside its `corroboration`.

Version 3 adds the optional Annex M with 18 review cases, four schema cases, the [PDF asset fixture](../fixtures/export/), a 1,200-link chain and command-line checks. It leaves every version 2 expectation intact. The new claim is separate from Annex F. The differential corpus continues to cover the Annex F commands.

Version 4 adds 13 review cases, five direct comparisons, one history case and eight negative schema cases. The 31 review cases exercise change causes, typed metadata, source owners, risk transitions and direct manual evidence. Three include full comparisons for the reader and the Go schema checks. The command checks exercise aliases across roots, missing Git objects, adoption and quoted Unicode line breaks. The export fixture uses Annex C.1 test names. Version 3 readers need to implement the revised Annex M result before claiming version 4. The trace wire version remains 0.3.

Version 5 adds seven review cases for profile-defined verification kinds and exact numbers, a malformed Unicode case, and two duplicate-row schema cases. Review items carry their effective `kind`. Complete comparisons check diagnostic contents independently of order. Directory read failures, unavailable required blobs and missing unrelated assets exercise both comparison commands. The 38 review cases cover optional Annex M.

### Checking selection independently of the indexes

Run `.venv/bin/python draft/0.3/conformance/check_selection.py` from the repository root. This supplementary check scans all links repeatedly until each selection stops growing. It compares M.2 with the expected case views and exercises every starting ID on 100 generated graphs. The two calculations share the parsed graph. This check makes no separate conformance claim.

## Differential harness

[differential.py](differential.py) runs any reader that claims the command profile (Annex F) over 476 small trees at the edges of the text, [differential/corpus.json](differential/corpus.json), and compares what it reports with [differential/reference.json](differential/reference.json), the reference reader's summaries. It is a convergence aid for a new reader and no part of the suite: agreement with the reference summaries supports no conformance claim, since the reference reader is not the oracle; the text is. A difference is a question for the text. Settled there with a case, it is fixed in whichever reader read it the other way, and the case, not the corpus, enters the suite.

```sh
python3 draft/0.3/conformance/differential.py run --reader "my-reader" --out mine.json
python3 draft/0.3/conformance/differential.py compare draft/0.3/conformance/differential/reference.json mine.json
```

The script needs Python 3 and Git and nothing of this repository's reader. For each tree it writes the files to a temporary directory and runs `check` as json and as sarif, `context` as json and text for the tree's targets, and, for a tree with a base, `check --base HEAD` in a Git repository whose one commit is the base. A summary keeps a subset of what Annex D.2 compares: the codes, the items with their risk relevance, the link tuples with their origins and corroboration, and `impact`, with the file of each diagnostic, the SARIF rules, levels and files, the exit codes and the Annex G text of a context that resolves. Of what D.2 compares it leaves out the subjects of diagnostics, SARIF logical locations among them, and `observedIn`, which the cases compare, and change information, which the `histories` cases pin; it also leaves out what D.2 does not compare, the order of diagnostics, messages and hints, and codes of a tool's own. The corpus covers scalar types in every item field, wire versions in each kind of file, keys and extensions, paths and anchors, link entries, tags in Go, TypeScript and Python, profiles, external items, includes and nested roots, derived lines, contexts and impacts. Its generator is deterministic and committed with its output, so a third party and CI see the same inputs: `differential.py check`, which CI runs, fails when the corpus is not what `differential.py generate` writes or the reference reader no longer gives the committed summaries.
