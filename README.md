# IT ticket triage (NLP)

A small text classifier that reads an IT support ticket and predicts its **category** (access, network, hardware, software, SAP, email) and **priority** (P1 to P4). It uses TF-IDF features and logistic regression, and a browser page runs the trained model so you can type your own tickets.

**Live demo:** https://farizzul0307-afk.github.io/ticket-triage-nlp/

All tickets are synthetic, generated from templates. No real tickets or company data are used.

## What makes the evaluation honest

- **Unseen templates.** The test set only contains sentence patterns the model never saw in training. A random split of templated text would score near 100% and prove nothing.
- **Typo noise.** A second test adds random letter swaps.
- **Baselines.** The model is compared with always guessing the most common class, hand-written keyword rules and naive Bayes.
- **Error analysis.** The page shows the confusion matrix and explains where the model fails.

## Results

| Method | Unseen templates | Unseen + typos |
|---|---|---|
| Most common class | 15.3% | 18.9% |
| Hand-written keyword rules | 96.8% | 85.2% |
| Naive Bayes | 87.4% | 78.4% |
| Logistic regression | 95.1% | 80.3% |

Priority accuracy is 95.6% on unseen templates.

- My hand-written keyword rules score highest. I wrote them after reading the templates, so they have an unfair advantage on this data. I report it anyway.
- Most of the logistic regression mistakes are one held-out software template ("excel freezes when I apply a filter to the sheet"). Its key words never appeared in training, so the model had nothing to go on.
- Priority is high because the generator puts clear cue words ("urgent", "no rush") in the text. Real tickets rarely do.

## Limits

- Synthetic, template-based tickets are far easier than real ones. Treat the scores as a test of method, not as expected real-world performance.
- Only 10 templates per category and a 300-word vocabulary, so the model is small by design.
- The browser demo uses weights rounded to one decimal. It agreed with scikit-learn on all 62 test tickets used to check it.

## Run it

```bash
pip install numpy scikit-learn pytest
python -m pytest -q          # 7 tests
python -m tickets.model      # writes docs/results.json and docs/model.json
```

## Layout

```
tickets/generate.py   template-based synthetic tickets (typo noise uses a separate random stream)
tickets/model.py      TF-IDF + logistic regression, template split, baselines, model export
tests/                7 tests (including that train and test templates never overlap)
docs/index.html       the demo page (GitHub Pages)
docs/model.json       trained weights used by the page
docs/results.json     evaluation results shown on the page
```

## Licence

MIT
