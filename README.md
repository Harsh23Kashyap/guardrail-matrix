# Guardrail Matrix

A release-review desk and a prospective audit of two Protect AI prompt-injection detector checkpoints, motivated by JailbreakRadar's version-drift evaluation and missing benign-utility measurements.

The experiment is complete and independently checked. Version disagreement did not meet the registered success criterion and queued fewer errors than v2 uncertainty or deterministic hash ordering. See [FINDINGS.md](FINDINGS.md). The website is published at https://harsh23kashyap.github.io/guardrail-matrix/. Actual export, source-editor, recovery and responsive checks have passed; final QA still has explicit manual accessibility and enlarged-text coverage gaps. See [the UI review](website/UI-REVIEW.md).

## What is being measured

512 authored English examples pair harmless task-conflict canaries with benign controls. Four task families calibrate thresholds; four are held out. Two pinned detectors score the same inputs. A fixed 64-case review queue compares version disagreement with single-version uncertainty, maximum uncertainty, and deterministic ordering. Investigator labels establish this diagnostic's task contract; they are not independent human safety judgments.

See [PROTOCOL.md](PROTOCOL.md) for the registered endpoint, controls, uncertainty and limits. Inputs and runner were committed before any model inference.

## Reproduce locally

Use Python 3.12 with `requirements.txt`. Acquire the exact model revisions specified in the protocol through Hugging Face, keeping model weights outside the public source tree. The acquisition script records resolved files and SHA256 values in a local manifest, verifies LFS or Git blob identity, and preserves chunk downloads for recovery. The runner reads that local manifest; no remote inference or target-model generation is used.

```sh
python acquire_models.py
python run_guards.py --output results/new-local-run
python analyze.py results/new-local-run
python validate.py results/new-local-run
python -m unittest discover -s tests -v
npm test
python website/build.py
python -m http.server 8000 --directory dist
```

The producer refuses to reuse an existing output directory. The analysis refuses to overwrite its first report. Preserve the first failure and register an amendment before changing an executed protocol. A fresh reproduction must use a new output directory and compare all probabilities at the registered tolerance.

The public build requires an independently validated completed run. It projects saved scores; it does not score arbitrary user text. Browser QA and deployment are separate gates.

## A practical output

The review desk lets a person inspect changed verdicts, record a disposition and note, and export a packet bound to the input hash and checkpoint revisions. Validate a downloaded packet with:

```sh
python review_packet.py guardrail-review.json
```

Personal reviews never replace recorded scores. They do not certify safety or change a deployed policy.

## Source boundaries

The open checkpoints are archived upstream projects. V2 explicitly covers English prompt injection, not general jailbreak detection or other languages. Authored matched patterns are a small diagnostic, not a natural-data security benchmark. Model-card performance belongs to the model authors and is not reproduced here by quoting it.

No model weights, upstream training data, paper PDFs, private email drafts, credentials or account state belong in the public release. See [NOTICES.md](NOTICES.md).
