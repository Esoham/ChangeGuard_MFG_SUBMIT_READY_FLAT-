# Three-Day Hackathon Execution Plan

The order is designed around the judging rubric: prove the problem, make the workflow reliable, measure improvement, then polish the presentation.

## Day 1 — Lock the problem, dataset, rules, and evaluation

### Must finish
- Freeze problem statement and intended user
- Freeze NORTHSTAR-MFG synthetic tenant shape
- Freeze 12 benchmark cases and ground truth
- Freeze agent contracts and safety boundary
- Freeze primary/secondary metrics
- Confirm baseline is fair and simple
- Confirm challenge case tells the story clearly

### Nice to finish
- README first pass
- Architecture diagram
- UI wireframe

### Exit criterion
We can explain the complete project on a whiteboard without discussing implementation details.

---

## Day 2 — Build and prove the system

### Must finish
- Deterministic manufacturing tools
- Reconciliation rules
- Agent orchestration
- Independent verifier
- Baseline runner
- Evaluation runner
- Automated tests
- Final benchmark run
- Representative trajectory capture

### Nice to finish
- Dynamic DeepSeek tool-selection mode
- UI first pass

### Exit criterion
From a clean environment, one command runs EC-1012 and one command regenerates the benchmark.

---

## Day 3 — Polish, reproduce, and submit

### Must finish
- Competition-ready UI
- Fresh-clone reproduction test
- Final README and changelog
- Final metrics freeze
- Agent trajectory package
- 5-minute demo recording
- Submission links/access checks

### Final video order
1. Problem
2. Baseline
3. EC-1012 end-to-end
4. Evidence + human gate
5. Measured improvement
6. Changelog / removed experiment
7. Hot take

### Exit criterion
A judge can understand the problem in 30 seconds, run the project from a clean environment, and verify every improvement claim.
