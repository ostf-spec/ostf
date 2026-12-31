#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Reproduce the bidirectional review measurements without network access."""
import pathlib
import statistics
import subprocess
import sys
import time

import reader

HERE = pathlib.Path(__file__).resolve().parent
EXPORT = HERE.parent / "fixtures" / "export"


def median_ms(call, repetitions=9):
    call()  # warm-up
    elapsed = []
    for _ in range(repetitions):
        start = time.perf_counter()
        call()
        elapsed.append(1000 * (time.perf_counter() - start))
    return round(statistics.median(elapsed), 2)


def fanout(n):
    files = {}
    rows = ['ostf: "0.3"', 'items:', '  - {id: T, type: threat, text: Shared threat}']
    for i in range(n):
        rows.append(f"  - {{id: C{i}, type: control, text: Rule {i}, controls: [T], code: [c{i}], tests: [t{i}]}}")
        files[f"c{i}"] = files[f"t{i}"] = ""
    files["trace.yaml"] = "\n".join(rows) + "\n"
    return files


def main():
    example = reader.Analysis(reader.Tree(EXPORT))
    for target in ("R-PDF", "T-FETCH", "ASVS-SSRF", "report.py#export_assets", "report.py#resolve_asset",
                   "test_report.py#TestReport.test_approved", "test_report.py#TestReport.test_remote"):
        direct, ok = reader.context(example, target)
        review, resolved = reader.review(example, target)
        view = review["current"]
        assert ok and resolved and len(view["items"]) == 5 and len(view["links"]) == 8 and len(view["tests"]) == 2
        print(target, "links, context / review:", len(direct["links"]), "/", len(view["links"]))
    files = {path: example.files[path] for path in example.files}
    files["trace.yaml"] = files["trace.yaml"].replace(b'revision: "7"', b'revision: "8"')
    edited = reader.Analysis(files)
    direct = reader.impact(example, edited, "main")
    view = reader.review_base(example, edited, "main")["current"]
    assert direct["items"]["changed"] == view["starts"] == ["R-PDF"]
    print("revision only, direct tests / review candidates:", len(direct["tests"]), "/", len(view["tests"]))

    # Interleave sizes to spread changes in machine load across both samples.
    sizes = (1000, 2000)
    graphs = {size: reader.Analysis(fanout(size)) for size in sizes}
    samples = {size: [] for size in sizes}
    for size, graph in graphs.items():
        result, resolved = reader.review(graph, "T")
        assert resolved and not graph.failed() and len(result["current"]["links"]) == 3 * size
    for _ in range(31):
        for size, graph in graphs.items():
            start = time.perf_counter()
            reader.review(graph, "T")
            samples[size].append(1000 * (time.perf_counter() - start))
    for size in sizes:
        files = graphs[size].files
        print(size, "controls, median ms to build review:", round(statistics.median(samples[size]), 2))
        branch, resolved = reader.review(graphs[size], "c1")
        assert resolved and [i["id"] for i in branch["current"]["items"]] == ["C1", "T"]
        assert branch["current"]["tests"] == ["t1"] and len(branch["current"]["links"]) == 3
        print(size, "controls, median ms for one file:", median_ms(lambda: reader.review(graphs[size], "c1"), 101))
        print(size, "controls, median ms including parsing and JSON:",
              median_ms(lambda: reader.review_json(reader.review(reader.Analysis(files), "T")[0], pretty=True), 5))

    cmd = [sys.executable, str(HERE / "reader.py"), "review", "R-PDF", "--format", "json"]
    print("export CLI, median ms:", median_ms(lambda: subprocess.run(cmd, cwd=EXPORT, stdout=subprocess.DEVNULL, check=True)))


if __name__ == "__main__":
    main()
