#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Cross-check Annex M.2 by scanning D.2 rows to a fixed point.

This development check shares the parser, graph, and link spelling with the
reader. Starting IDs come from the cases or the generator. The selection here
uses neither the reader's indexes nor its traversal.
"""
import json
import pathlib
import random

import reader


def select(graph, kinds, starts):
    ids = {item["id"] for item in graph["items"]}
    errors = {d.get("subject") for d in graph["diagnostics"] if d["code"] in ("UNSUPPORTED_LANGUAGE", "BROKEN_LINK")}
    # A whole-file anchor equal to an ID is invalid under OSTF-132.
    edges = [link for link in graph["links"] if link["source"] in ids]
    anchors = [link for link in graph["links"] if link["source"] not in ids]
    selected = set(starts) & ids
    for start, end in (("target", "source"), ("source", "target")):
        while True:
            extra = {link[end] for link in edges if link[start] in selected} - selected
            if not extra:
                break
            selected.update(extra)
    links = [link for link in edges if link["source"] in selected or (
        link["target"] in selected and link["type"] == "verifies" and kinds[link["source"]] == "verification")]
    selected.update(link["source"] for link in links)
    bound = [link for link in anchors if link["target"] in selected]
    tests = {link["source"] for link in bound if link["type"] == "verifies"} - errors
    return sorted(selected), sorted(reader.identity(link) for link in links + bound), sorted(tests)


def generate(rng):
    """Shared tests, risks, refinements and inspections with multiple targets."""
    items, files = [], {}

    def pick(prefix, count):
        return [prefix + str(i) for i in rng.sample(range(count), rng.randint(0, min(3, count)))]

    for i in range(12):
        code, test = f"code{i}", f"check{i % 5}"
        files[code] = files[test] = ""
        items.append(dict(id=f"R{i}", text="Rule", refines=pick("R", i), controls=pick("T", 3), code=[code], tests=[test]))
    for i in range(3):
        items.append(dict(id=f"T{i}", type="risk", text="Risk"))
    for i in range(7):
        files[f"proof{i}"] = ""
        targets = [f"R{j}" for j in range(12)] + [f"V{j}" for j in range(i)]
        items.append(dict(id=f"V{i}", type="verification", text="Inspect", verifies=rng.sample(targets, rng.randint(0, 3)),
                          tests=[f"proof{i}"]))
    files["trace.yaml"] = json.dumps({"ostf": "0.3", "items": items})
    return reader.Analysis(files)


def main():
    cases = json.loads(pathlib.Path(__file__).with_name("cases.json").read_text())["reviews"]
    views = 0
    for case in cases:
        for name, key in (("current", "files"), ("before", "base")):
            if key not in case:
                continue
            analysis = reader.Analysis(case[key])
            kinds = {i: analysis.vocabulary["types"][item["type"]]["kind"] for i, item in analysis.items.items()}
            want = case["expect"][name]
            got = select(analysis.result(), kinds, want["starts"])
            assert got == (want["items"], want["links"], want["tests"]), (case["id"], name)
            views += 1
    print(f"{len(cases)} review cases, {views} views match M.2 by repeated scans")

    rng = random.Random(23047)
    count = 0
    for _ in range(100):
        analysis = generate(rng)
        assert not analysis.failed(), analysis.diagnostics
        graph = analysis.result()
        kinds = {i: reader.DEFAULT_TYPES[item["type"]] for i, item in analysis.items.items()}
        for start in analysis.items:
            result = reader.review(analysis, start)[0]["current"]
            got = ([i["id"] for i in result["items"]], [reader.identity(link) for link in result["links"]], result["tests"])
            assert got == select(graph, kinds, [start]), (count, start)
            count += 1
    print(f"{count} selections match on 100 generated graphs")


if __name__ == "__main__":
    main()
