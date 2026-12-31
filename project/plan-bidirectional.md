<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Bidirectional review plan

**Question.** If a handbook clause changes on its own, can the reviewer find the safeguard, its reason, the two responsible functions and the checks? Can a maintainer start at either function and recover the same obligation? Use a small PDF asset example, with a requirement and a control implemented in different places. The original review used a synthetic scenario. Measure trace retrieval here, not the accuracy of a security reviewer.

## Decisions and order of work

1. Fix the expectations below before changing the reader. Measure the existing `context` and `check --base` on the example. Keep both useful for direct questions.
2. Add a separately claimable Annex M and a read-only `review` command. Write each link once. Walk back to dependents, then forward to the reasons they exist. Stop there so that sharing a risk does not pull in every other feature. Explain each result with the actual links. Compare views independently so removed facts stay visible.
3. Use OSTF-113 to pin an external clause and OSTF-121 to map a local safeguard to a versioned objective. Keep risk relevance (OSTF-120), anchors (OSTF-132), direct impact (D.3) and context (F.3) intact. Clarify scope and separate claims in OSTF-100 and OSTF-163. Publish the optional result schema, fixed cases and a new suite version under OSTF-170. No new Core keys or stored inverses.
4. Run the existing suite, differential corpus and Go checks. Compare the same queries again. Measure scale, look for repeated scans, and repeat after corrections. Show both entry points and a clause-only change on the website using real output from the pinned draft.
5. Before promotion, ask another implementation to reproduce the new cases. Replay benign and defective changes on real projects with a frozen review protocol. Measure omissions, false positives, context size and reviewer time separately. Leave external synchronization, CI evidence, approval and cross-repository indexing to their owners.

## Acceptance criteria

| Measure | Target |
| --- | --- |
| PDF example | All expected items, edges and bound tests from the clause, threat, catalog objective, both functions and both tests. A revision-only edit recovers both functions and both tests. |
| Precision | Zero extra sibling branches through a shared risk or objective, zero duplicate links or tests, zero broken or historical-only tests recommended as current. |
| Robustness | Exercise link-only edits, a deletion, a cycle, a manual check, unbound and unlinked targets, an invalid view, a deep chain and an unchanged tree. |
| Simplicity | 26 Core requirements, unchanged six-line start, no new declarations, no changes to existing direct output or exit codes. |
| Performance | On this development machine, median under 100 ms to select and materialize a full 2,000-control review from an analyzed graph. Doubling from 1,000 should take under 3.5 times as long. Exclude parsing, Git and serialization. Report end-to-end time separately. |
| Integration | Existing fixtures, 476 differential inputs, new cases and schema checks pass. The website serves the pinned bytes, examples reproduce, and pages fit desktop and phone widths. |

## Measurements on the proposed revision

Reproduce from the repository root after `python3 draft/0.3/conformance/run.py` with `.venv/bin/python draft/0.3/conformance/measure_review.py`. The baseline is the existing command on the same input. Its direct scope is intentional.

| Entry point in [the PDF example](../draft/0.3/fixtures/export/) | Links in context | Links in review |
| --- | ---: | ---: |
| Handbook requirement, export function or positive test | 3 | 8 |
| Threat or ASVS objective | 1 | 8 |
| Resolver or negative test | 6 | 8 |

All seven reviews matched the expected five items, eight links and two bound tests, including the inspection as an item. Editing just the revision gave one direct test under `check --base` and both candidates under `review --base`. The example tests exercised asset selection only. These counts measure retrieval on a fixed example. They cannot establish that a link is correct or that a review will catch a defect.

**Scale.** On the four-CPU Linux development machine with Python 3.12, each generated control has its own file and test and shares a single threat. The median of 31 interleaved full selections was 14.38 ms for 1,000 controls and 44.59 ms for 2,000 controls (6,000 links), a factor of 3.10. The latter took 1.23 s including in-memory YAML parsing and JSON encoding. A fresh CLI invocation on the small export example took 162 ms including startup. Timings vary with machine load and are observations, not CI gates.

**Iteration.** A forbidden cycle first exposed a stale reverse index. Building both indexes after cycle rejection fixed it. A single-file lookup on the larger graph then took 5.15 ms scanning links. Indexing bound links by file reduced the median to 0.10 ms over 101 lookups, returning only one control, its threat and three links. The full selection visits each item once per direction before sorting. The reader now checks YAML events during loading and reads Git batch output sequentially.

**Repository check.** With the default [10,000-file generator](../draft/0.3/conformance/generate_tree.py), commit a baseline, edit only the text of `R-0000` and run `ostf review --base HEAD --format json`. A local end-to-end run took 4.7 s and selected `R-0000` and its refinement `R-0001`, 12 links and two tests, with no diagnostics.

**Limits.** The review spans one root and follows declared or tagged links. Missing declarations, a stale external copy, or an undocumented dependency can still hide relevant work. Only a second implementation and independently reviewed data can test whether the rules generalize. The Python and Go checks here validate the reference implementation and schemas, respectively.

## Review follow-up for suite version 4

The first review exposed changes for which an empty selection was misleading. The acceptance test now also requires an explicit reason for every starting ID, an offline error for an unreadable base, and a manual inspection attached to a selected requirement even when a more specific control was the starting point.

| Question | Observed on the revised reader |
| --- | --- |
| Can a comparison silently skip security changes? | Tests for boolean versus number, changed ownership and a change in computed risk relevance all select the affected item. Changing a URL used only for display has no effect. |
| Can a reviewer identify the change? | `causes` names the field, anchor or link. The selected items show both versions of the typed attributes and owning root when present. |
| Can the reader compare without fetching? | Both filtered Git clones kept their missing objects. Missing blobs and trees gave exit 2. A new directory in a readable checkout was treated as adoption. |
| Does review keep the graph small? | An inspection shared by two requirements was included from the resolver side. The other requirement and the other control of the same threat were excluded. |
| What stayed compatible? | Wire version 0.3, all 26 Core requirements, the minimal example and 476 differential summaries. Correcting typed comparisons, alias precedence, nested failures and unavailable Git history changes earlier incorrect results. Annex M comparison clients must read the new `causes` member. |

The [suite](../draft/0.3/conformance/README.md) now has 31 review cases, 30 direct impact cases, nine histories and 46 schema cases. Three full before/current comparisons exercise item details, origins, risk flags and diagnostic locations. All seven PDF entry points still yielded five items, eight links and two test candidates.

On the same four-CPU development environment, 31 interleaved selections took a median 10.48 ms for 1,000 controls and 28.75 ms for 2,000 (2.74 times). The latter took 1.46 s with in-memory parsing and JSON encoding. One file on that graph took 0.22 ms, and a fresh export command took 285 ms. The 10,000-file Git comparison above took 4.84 s and returned exactly `{"R-0000":{"fields":["text"]}}` as its causes, two items, 12 links and two tests. These measurements meet the stated selection targets. Timing differences across runs also reflect machine load.

The remaining release gate in [OSTF-170](../draft/0.3/ostf.md#OSTF-170) requires an independently maintained implementation and evidence of real use by two organizations. The regression checks and review of this draft do not establish either condition.

## Second review and suite version 5

The second review confirmed the first set of fixes and exposed three more ways to misread a change. Unreadable directories could appear empty, an unrelated missing Git blob could block a valid comparison, and reclassifying a custom inspection could remove manual evidence without a cause. The revised reader distinguishes directory access failures, unused objects and required files. Each review item now shows its effective `kind`. A change of kind starts a review even when risk relevance stays the same.

Suite 5 includes 38 review cases and 48 schema cases. It also checks exact decimal comparisons, malformed Unicode escapes, large integers and duplicate rows. The full-result checks compare diagnostic contents regardless of order. The [selection cross-check](../draft/0.3/conformance/check_selection.py) matched all 64 case views and all 2,200 generated selections. Both methods used the same underlying analyzer.

The repeated 31-sample measurement gave 10.73 ms at 1,000 controls and 30.19 ms at 2,000 (2.81 times). The latter run took 0.19 ms for a single file. The eight-link example took 185 ms from a fresh CLI process. These measurements cover the reference reader on synthetic inputs. There is no measured defect-detection rate or user study for Annex M.
