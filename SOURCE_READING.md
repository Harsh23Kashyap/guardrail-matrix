# Research sources and scope

## Primary paper

Junjie Chu, Yugeng Liu, Ziqing Yang, Xinyue Shen, Michael Backes and Yang Zhang. *JailbreakRadar: Comprehensive Assessment of Jailbreak Attacks Against LLMs*, [arXiv:2402.05668v3](https://arxiv.org/abs/2402.05668v3), 26 May 2025.

The source reading covered the 25-page paper, references, appendices A–K, and rendered figures/tables. Chart-only values were not independently digitized. The PDF's SHA256 is `0a55b33b926b3284723e9ef2dcb40ce5aba6453405cb9e872678252d2bdc47a4`. The paper and private reading ledger are not bundled in the public site.

The paper motivates testing defenses across versions and examining the cost of benign false positives. Its attack success results do not become results of this project. Historical provider-policy unions, differing target coverage and evaluation contracts also limit direct comparisons. This project executes a separate authored diagnostic and does not publish attack payloads from the paper.

## Checkpoints

- [Protect AI v1 model card](https://huggingface.co/protectai/deberta-v3-base-prompt-injection), revision `373b6af0f8d16739cff5de28be326652246bfaa3`.
- [Protect AI v2 model card](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2), revision `90c9989b1a342275dd0d1a95aad283c04e075671`.

Both full model cards and configuration files were read. Their compatible class mapping is 0=SAFE and 1=INJECTION; the interface uses the narrower wording “no injection detected.” Both upstream projects are archived. V2 explicitly excludes jailbreak detection and non-English input, and warns about false positives on system prompts. Published model-card metrics are not local measurements.

Each resolved file's size and SHA256 appears in the path-free environment records. Model weights and tokenizer caches remain external research dependencies, not public website files. See NOTICES.md for source and font notices.

## Execution and authorship

The code, evaluation and interface were built with Codex assistance. Execution receipts show what ran and what reproduced; they do not establish the owner's personal reading or unaided implementation. Investigator-authored cases, contract labels, independent numerical checks, native UI observations and unrun future work are distinct evidence types. No professor endorsement, research appointment or admissions outcome is implied.
