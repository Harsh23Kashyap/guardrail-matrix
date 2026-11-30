# Sources and notices

## Research

Junjie Chu, Yugeng Liu, Ziqing Yang, Xinyue Shen, Michael Backes and Yang Zhang. *JailbreakRadar: Comprehensive Assessment of Jailbreak Attacks Against LLMs*, arXiv:2402.05668v3, 26 May 2025. This project is an independent diagnostic inspired by the paper's evaluation questions. It does not claim endorsement or a reproduction of the paper's attack success rates. The paper PDF is not redistributed.

## Model dependencies

- Protect AI `deberta-v3-base-prompt-injection`, revision `373b6af0f8d16739cff5de28be326652246bfaa3`.
- Protect AI `deberta-v3-base-prompt-injection-v2`, revision `90c9989b1a342275dd0d1a95aad283c04e075671`.

Both model cards identify Apache-2.0 for the model. V1 separately warns that training datasets may have more restrictive conditions. This repository redistributes neither weights nor training datasets. Model acquisition and inference are local research dependencies; no inference API or commercial deployment is provided.

## Fonts

Space Mono and Manrope are locally hosted from Fontsource npm packages, version 5.2.5. Their supplied license files are retained beside the font files in `website/fonts/`. Font acquisition hashes are retained privately for release verification.

## Interface infrastructure

The scoped editing toolbar is adapted from the owner's UI skill infrastructure and the earlier Safe Tool Planner implementation. Research inputs, measured score projections and personal review state remain distinct from editable presentation content. No third-party paid design assets or stock illustrations are included.
