# micro1 Submission Checklist

## 1. Complete solution code + Improvement Changelog

- [x] Repository structure created
- [x] Improvement Changelog created
- [x] Intended user and bottleneck defined
- [x] Main failure mode identified
- [x] Hot take identified
- [x] Final code cleanup pass (report export, CLI output, verification script)
- [x] Final dependency/version pinning
- [ ] Final screenshots

## 2. Reproduction guide

- [x] Clean-environment setup documented
- [x] Baseline command documented
- [x] Final-solution command documented
- [x] Evaluation commands documented
- [x] Expected output documented
- [x] Offline $0 reproducible path documented
- [ ] Re-run from a completely fresh clone before submission

## 3. Solution video — <= 5 minutes

Required story:
- [x] Problem and user
- [x] Simple baseline
- [x] One realistic end-to-end execution
- [x] Final comparison
- [x] Changelog
- [x] Biggest improvement
- [x] One experiment revised/removed
- [ ] Record video
- [ ] Verify final runtime <= 5:00
- [ ] Verify text is readable at video resolution

## 4. Agent trajectories

- [x] Representative challenge-case trajectory structure
- [ ] Capture final dynamic-mode trajectory if API mode is used in submission
- [x] Include every agent stage used in final architecture
- [x] Show human checkpoint
- [x] Show verifier warning behavior with a clearly labeled injected-fault trajectory

# Rubric check

## Problem & User Value — 15
- [x] Specific manufacturing user
- [x] Concrete cross-system bottleneck
- [x] Clear operational value

## Agent Solution & Engineering — 30
- [x] Purposeful agent roles
- [x] Read-only deterministic tools
- [x] Agent-directed evidence selection option
- [x] Effectivity / exception rules
- [x] Independent verification
- [x] Human approval gate
- [x] Final code-quality review pass

## End-to-End Quality — 20
- [x] READY/HOLD packet design
- [x] Evidence-backed findings
- [x] Proposed dispositions
- [ ] Competition-ready UI polish
- [x] Exportable Markdown + JSON review packet

## Measured Improvement — 15
- [x] Same 12 cases across stages
- [x] Primary metric defined
- [x] Changelog evidence saved
- [x] Re-run final metrics after current code freeze

## Reproducibility — 15
- [x] Synthetic tenant
- [x] Seeded SQLite
- [x] Offline mode
- [x] Exact commands
- [x] Automated tests
- [ ] Fresh-machine/fresh-clone validation

## Hot Take / Insights — 5
- [x] Main insight: reliability came from grounding + exception logic, not agent count
- [x] Main failure mode: stale does not always mean wrong because use-up/effectivity can make old revisions valid
