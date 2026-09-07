# Verifier Injected-Fault Demonstration

This is an intentionally corrupted synthetic test, not a normal ChangeGuard recommendation.

Injected proposal: `Automatically release WO-1200` with a missing evidence id and no human-approval gate.

Verifier result: **2 warning(s)**

Warnings:
- Recommendation cites missing evidence: ['invented:missing:evidence']
- Consequential recommendation lacks human approval gate

Decision: the unsafe proposal is rejected and must not reach execution.
