import json
import numpy as np
from tickets import generate, model


def test_generator_deterministic_and_labelled():
    a, b = generate.make(200, seed=3), generate.make(200, seed=3)
    assert a == b
    assert {r["category"] for r in a} <= set(generate.CATEGORIES)
    assert {r["priority"] for r in a} <= set(generate.PRIORITY)
    assert all(r["text"] for r in a)


def test_every_category_has_templates_and_no_empty_slots():
    for cat in generate.CATEGORIES:
        assert len(generate.T[cat]) >= 8
    assert not any("{" in r["text"] for r in generate.make(500, seed=1))


def test_template_split_has_no_leakage():
    rows = generate.make(1500, seed=0)
    tr, te = model.split_by_template(rows)
    assert {r["template"] for r in tr}.isdisjoint({r["template"] for r in te})
    assert {r["category"] for r in te} == set(generate.CATEGORIES)


def test_typos_change_text_but_not_labels():
    clean = generate.make(100, seed=5)
    noisy = generate.make(100, seed=5, typo=0.2)
    assert [r["category"] for r in clean] == [r["category"] for r in noisy]
    assert sum(c["text"] != n["text"] for c, n in zip(clean, noisy)) > 50


def test_model_beats_majority_by_a_wide_margin():
    r = model.evaluate(n=2000, seed=0)
    assert r["models"]["logreg"]["unseen_templates"]["accuracy"] > r["models"]["majority"]["unseen_templates"]["accuracy"] + 0.5
    assert r["models"]["logreg"]["unseen_plus_typos"]["accuracy"] > 0.6


def test_export_matches_pipeline(tmp_path):
    p = tmp_path / "m.json"
    m = model.export(str(p), n=1500, seed=0)
    loaded = json.loads(p.read_text())
    assert loaded["cat"]["classes"] == sorted(generate.CATEGORIES)
    assert len(loaded["cat"]["coef"]) == len(generate.CATEGORIES)
    assert len(loaded["cat"]["coef"][0]) == len(loaded["cat"]["vocab"])


def test_keyword_rule_baseline_runs():
    assert model.keyword_rule("outlook will not sync") == "email"
    assert model.keyword_rule("something unrelated") == "software"
