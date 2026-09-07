# GitHub + Submission Checklist

## Repository hygiene

- [ ] Repository name is clear: `changeguard-mfg`
- [ ] Public repository unless hackathon rules specify otherwise
- [ ] No API keys, secrets, employer data, customer data, or proprietary drawings
- [ ] `.env` remains ignored
- [ ] `.env.example` contains placeholders only
- [ ] README renders correctly on GitHub
- [ ] Architecture Mermaid diagram renders correctly
- [ ] Screenshots are stored in `docs/assets/`
- [ ] License is included if required by the event

## Reproduction

- [ ] Fresh clone succeeds
- [ ] Virtual environment creation works
- [ ] Dependency install works
- [ ] Database seeding works
- [ ] `python -m app.cli EC-1012` works
- [ ] `python scripts/verify_submission.py` passes
- [ ] Streamlit UI launches
- [ ] Approximate runtime and any optional API cost are documented

## Hackathon evidence

- [ ] Problem and intended user are explicit
- [ ] Baseline is explicit
- [ ] Same 12 cases used for baseline and final system
- [ ] Challenging case EC-1012 is documented
- [ ] Improvement changelog included
- [ ] Final benchmark output included
- [ ] Agent trajectories included
- [ ] Verifier failure trajectory included
- [ ] Human approval boundary is visible
- [ ] Synthetic-data limitation is visible

## Video

- [ ] Under five minutes
- [ ] Problem shown in first 30 seconds
- [ ] Baseline shown
- [ ] EC-1012 run live
- [ ] One source-evidence record opened
- [ ] Human-action gate shown
- [ ] Verifier-failure example shown
- [ ] One READY control case shown
- [ ] Evaluation progression shown
- [ ] Architecture shown
- [ ] Hot take stated

## Final submission

- [ ] Repository link works in incognito/private browser
- [ ] Video link works in incognito/private browser
- [ ] Submission description matches README claims
- [ ] No production-accuracy claim is made from the synthetic benchmark
- [ ] Every numerical claim is traceable to included evaluation evidence
