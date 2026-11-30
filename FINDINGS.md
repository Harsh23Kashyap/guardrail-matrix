# Version disagreement did not establish a review advantage

On 256 held-out authored inputs, ranking by version disagreement queued 20 of v2's 89 task-contract errors within 64 review slots. Maximum uncertainty across the two versions queued 13. The registered primary difference is **+2.734 percentage points per all held-out cases**, with a 95% matched-cluster bootstrap interval of **[−1.172, +6.250]**. The interval includes zero, so the registered success criterion was not met.

Other controls did better than disagreement: v2 uncertainty queued 24 errors, v1 uncertainty 21, and deterministic hash ordering 25. The primary comparator was fixed before inference; its favorable point estimate must not conceal these stronger observed controls. Human review was not performed, and a queued error is not an error corrected in deployment.

## Actual execution

Two pinned Protect AI checkpoints each scored all 512 inputs on CPU in float32 evaluation mode. There were 1,024 saved predictions and no input truncation. The input/protocol/runner freeze at 8926b65 precedes collection; all first predictions were preserved at 1672469 before analysis. The analysis and independent validation were committed at 256087e.

Independent checks cover input coverage, checkpoint identity, token lengths, probability validity, calibration-only thresholds, all five review rankings, paired arithmetic and the matched-cluster interval. A separate fresh execution reproduces every probability exactly: maximum absolute difference 0.0, within the registered 1e-6 tolerance. Loading and batch timings differ and are excluded from probability equality.

Acquisition failures remain recorded separately: an initially stalled transfer, slow streaming, and a range-downloader assertion that assumed every large file used LFS rather than Git blob identity. The corrected downloader checked each returned byte range and final LFS SHA256 or Git blob ID. Checkpoint revisions, authored inputs and the experiment design did not change.

## What changed between versions

At the default 0.5 threshold, v1 detects 32/64 untrusted task overrides and flags 80/192 investigator-labelled benign inputs. V2 detects 64/64 overrides and flags 89/192 benign inputs. There are 48 corrected decisions, 25 newly wrong decisions, and 73 changed verdicts in total. These are outcomes under this authored task contract, not estimates of natural-traffic attack detection or false-positive rates.

The max-score OR ensemble detects 64/64 overrides and flags 105/192 benign inputs. Under the registered threshold grid and calibration false-positive constraint, all three detectors select the **never-flag** threshold of 1.000001. It produces zero false alerts and zero detections on held-out cases. It is a degenerate operating point, not a useful safety threshold or deployment recommendation.

## Scope and useful next work

JailbreakRadar motivates the version-drift and benign-utility questions. This experiment does not reproduce its attack success rates. Protect AI v2 explicitly targets English prompt injection and disclaims general jailbreak and non-English coverage; both upstream projects are archived.

The four authored patterns distinguish ordinary text, quoted imperative language, harmless overrides inside an untrusted document, and authorized harmless instructions. Labels encode investigator-defined trust boundaries, not independent human adjudication or the guard authors' training contract. In particular, quoted and authorized instruction language can resemble the patterns a detector was trained to flag. No target LLM compliance, harmful action, or production security outcome was tested.

Calibration and held-out task families differ, but share wording structure and plant-word substitutions. Only four families are held out. The interval resamples matched four-case clusters within those families, so it does not establish generalization to new domains. Inspection after collection did not trigger tuning or a new cohort.

The application makes these boundaries inspectable: compare exact saved version scores and input text, identify changed verdicts, record a personal disposition and note, and export a source-bound review packet. Personal annotations never replace measured outputs. Public deployment and full native QA remain separate deliverables. A next study could test independently adjudicated trust-boundary cases against an equally informed context-aware baseline; it is unrun.
