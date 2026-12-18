"""TF-IDF + logistic regression, evaluated on tickets built from templates the model never saw."""
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from . import generate


def split_by_template(rows, holdout=1 / 3, seed=0):
    """Hold out whole templates: the test set uses sentence patterns never seen in training."""
    rng = np.random.default_rng(seed)
    per = {}
    for r in rows:
        per.setdefault(r["category"], set()).add(r["template"])
    test_t = set()
    for cat, ts in per.items():
        ts = sorted(ts)
        k = max(1, round(len(ts) * holdout))
        test_t |= set(rng.choice(ts, k, replace=False))
    tr = [r for r in rows if r["template"] not in test_t]
    te = [r for r in rows if r["template"] in test_t]
    return tr, te


def keyword_rule(text):
    t = text.lower()
    rules = [("sap", ["sap", "migo", "me21n", "va01", "miro", "vl01n", "mb51", "goods receipt", "purchase order"]),
             ("email", ["email", "outlook", "mailbox", "calendar", "inbox"]),
             ("network", ["vpn", "wifi", "internet", "network", "ethernet"]),
             ("hardware", ["laptop", "keyboard", "mouse", "monitor", "battery", "docking"]),
             ("access", ["password", "login", "locked", "account", "access"])]
    for c, kws in rules:
        if any(k in t for k in kws):
            return c
    return "software"


def build(kind="logreg", max_features=300):
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=max_features)
    clf = LogisticRegression(C=10, max_iter=2000) if kind == "logreg" else MultinomialNB(alpha=0.3)
    return make_pipeline(vec, clf)


def evaluate(n=3000, seed=0):
    rows = generate.make(n, seed)
    tr, te = split_by_template(rows, seed=seed)
    noisy = [r for r in generate.make(1200, seed + 1, typo=0.06) if r["template"] in {x["template"] for x in te}]
    Xtr, ytr = [r["text"] for r in tr], [r["category"] for r in tr]
    out = {"n_train": len(tr), "n_test": len(te), "n_noisy": len(noisy),
           "test_templates": sorted({r["template"] for r in te}), "models": {}}
    labs = generate.CATEGORIES
    for name, pipe in [("majority", make_pipeline(TfidfVectorizer(), DummyClassifier())), ("keyword_rules", None),
                       ("naive_bayes", build("nb")), ("logreg", build("logreg"))]:
        res = {}
        for tag, ds in [("unseen_templates", te), ("unseen_plus_typos", noisy)]:
            y = [r["category"] for r in ds]
            if pipe is None:
                p = [keyword_rule(r["text"]) for r in ds]
            else:
                pipe.fit(Xtr, ytr)
                p = pipe.predict([r["text"] for r in ds])
            res[tag] = {"accuracy": round(accuracy_score(y, p), 4), "macro_f1": round(f1_score(y, p, average="macro"), 4)}
            if name == "logreg" and tag == "unseen_templates":
                out["confusion"] = {"labels": labs, "matrix": confusion_matrix(y, p, labels=labs).tolist()}
                wrong = [(r["text"], r["category"], q) for r, q in zip(ds, p) if r["category"] != q]
                out["errors"] = [{"text": a, "true": b, "pred": c} for a, b, c in wrong[:8]]
        out["models"][name] = res
    # priority from the same text
    ptr, pte = [r["priority"] for r in tr], [r["priority"] for r in te]
    pp = build("logreg", 200).fit(Xtr, ptr)
    out["priority"] = {"accuracy": round(accuracy_score(pte, pp.predict([r["text"] for r in te])), 4),
                       "macro_f1": round(f1_score(pte, pp.predict([r["text"] for r in te]), average="macro"), 4)}
    return out


def export(path="docs/model.json", n=3000, seed=0):
    """Fit on ALL tickets and write the vocabulary, idf and weights so a browser can score text."""
    rows = generate.make(n, seed)
    X = [r["text"] for r in rows]
    cat = build("logreg").fit(X, [r["category"] for r in rows])
    pri = build("logreg", 200).fit(X, [r["priority"] for r in rows])
    v = cat.named_steps["tfidfvectorizer"]
    vp = pri.named_steps["tfidfvectorizer"]
    vocab = sorted(v.vocabulary_, key=v.vocabulary_.get)
    pv = sorted(vp.vocabulary_, key=vp.vocabulary_.get)
    c, p = cat.named_steps["logisticregression"], pri.named_steps["logisticregression"]
    m = {"cat": {"vocab": vocab, "idf": np.round(v.idf_, 2).tolist(), "classes": c.classes_.tolist(),
                 "coef": np.round(c.coef_, 1).tolist(), "b": np.round(c.intercept_, 1).tolist()},
         "pri": {"vocab": pv, "idf": np.round(vp.idf_, 2).tolist(), "classes": p.classes_.tolist(),
                 "coef": np.round(p.coef_, 1).tolist(), "b": np.round(p.intercept_, 1).tolist()}}
    json.dump(m, open(path, "w"), separators=(",", ":"))
    return m


if __name__ == "__main__":
    import sys
    r = evaluate()
    json.dump(r, open("docs/results.json", "w"), separators=(",", ":"))
    export()
    for k, v in r["models"].items():
        print(k, v)
    print("priority", r["priority"])
