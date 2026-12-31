<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Review a PDF export from either end

A report includes the available logo and signature. What prevents a user-supplied image name from turning into a server request? The feature and the safeguard have different owners, implementations and tests.

| Follow a link | What to inspect |
| --- | --- |
| `report.py#export_assets` implements `R-PDF` | The fictional handbook clause `EXPORT-16` at revision 7 and the positive test for available images |
| `C-LOCAL` refines `R-PDF` and controls `T-FETCH` | The local rule for resolving image names and the threat behind it |
| `report.py#resolve_asset` implements `C-LOCAL` | The allowlist and the negative test rejecting a remote image |
| `V-RENDER` verifies `C-LOCAL` | The manual inspection that still needs a reviewer |

The asset selector takes trusted bytes. It deliberately stops before rendering a PDF. Its unit tests cannot prove that a real renderer disables network access.

## Try it

From this directory with the current reference reader installed, run:

```sh
ostf review R-PDF
ostf review report.py#resolve_asset
ostf review T-FETCH
ostf review R-PDF --format json
python3 -m unittest -v
```

The three starting points return the same five items and eight links in this example. Compare [the JSON](review.json) with the [review rules](../../ostf.md#Annex-M). In a larger graph, a shared threat can have several controls. Starting at that threat includes them all. Starting at a specific safeguard stays on its branch.

Make two sibling copies of this directory named `original` and `edited`. In `edited/trace.yaml` change only `revision: "7"` to `revision: "8"`. Run both commands from `edited`. The reader uses `../original` as the base and `main` as its label.

```sh
ostf check --base main --base-tree ../original
ostf review --base main --base-tree ../original
```

If you edit the tracked fixture in place in a Git checkout, use `--base HEAD` without `--base-tree` for the uncommitted edit. Direct impact lists the feature test. The review also reaches the control test and the manual inspection. Read the before and current revisions, check the approved source, and decide which checks to run. A name in the output is never evidence of execution.

For a machine-readable comparison add `--format json`. The `causes` entry for `R-PDF` lists `revision`. To see a code-only cause, restore the original trace and change the body of `resolve_asset` in the edited copy. The `anchors` list for `C-LOCAL` identifies `report.py#resolve_asset` even though the recorded links stayed the same.

If a manual inspection applies to the entire clause, move `V-RENDER` to `verifies: [R-PDF]`. A review starting at the resolver still includes the inspection. Other controls that happen to share the threat stay outside this review.

## Adapt it

Give each independently reviewable clause a stable ID. For local requirements keep the wording in `text` and group it with `section` when generating documents. For an external clause, pin the native ID and revision, reproduce approved wording when permitted, and refresh those fields in a reviewed change. An external edit by itself is invisible to an offline reader.

The optional [profile](profile.yaml) uses `addresses` to map the safeguard to [OWASP ASVS v5.0.0-1.3.6](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv), the SSRF objective. This mapping covers only the image selection path. To use the default vocabulary alone, omit the profile reference, the `addresses` link, the ASVS item and its source.

For a shared catalog, an index can join an external reference to its owning root at a recorded revision ([Annex I](../../ostf.md#Annex-I)). Keep any unresolved references visible. Store run results and the reviewer’s decision against the exact revision outside the trace ([Annex J](../../ostf.md#Annex-J)).
