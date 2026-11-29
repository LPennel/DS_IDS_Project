# Final Submission and Dry Run Checklist
**Version:** v0.1 (2026-11-28) · **Prepared by:** Saif

Covers these Planner tasks:
- Clean final submission package (Lawson, 11/28)
- Create and verify final ZIP (Anthony, 11/29)
- Final project submission ready (Saif sign-off, 11/29)
- Perform full presentation dry run (team, 12/01)

Write your initials and the date in the "Done" column as you finish each step.

---

## A. Before packaging: last document updates (Saif, 11/28)
| # | Step | Done |
|---|---|---|
| A1 | Copy the new READMEs into place (Backend, ML, Alert, DB Manager, Frontend). Delete `README_Backend_Circuit_Breaker_addition.txt` and `README_Backend_JWT_addition.txt` | |
| A2 | Reproducibility guide: remove "Data-integrity validation and ML-output validation" and "final presentation/submission" from the "Not yet implemented" list. Leave Docker Compose there if it is still not done. | |
| A3 | Architecture document section 6.1: replace the "Saif to confirm" note with the real reason for Pub/Sub | |
| A4 | Anthony signs the ML validation record; Lawson saves his integrity-test image and REST output in `10_Testing` | |

## B. Clean final submission package (Lawson, 11/28)
Work on a copy in `99_Final_Submission`, never in the working folders.

| # | Step | Done |
|---|---|---|
| B1 | Copy only tested, approved files: folders 02-11 and `README_START_HERE.md` | |
| B2 | Remove environment and build folders: `.venv`, `__pycache__`, `node_modules`, `dist`, any `.env`, `baseline_code`, `backup`, `Archive` | |
| B3 | Run the secret scan below. Every hit must be a placeholder (`REPLACE_ME`) or a variable name, never a real value | |
| B4 | Check the folder structure against the folder map in `README_START_HERE.md` | |
| B5 | Demo database: confirm no plain-text "Test" user exists (`SELECT * FROM users;` shows only bcrypt hashes starting with `$2b$`) | |

Remove environment and build folders (PowerShell, inside `99_Final_Submission`):
```powershell
$S = "$env:OneDrive\Distributed_Network_IDS_Project\99_Final_Submission"
Get-ChildItem $S -Recurse -Directory -Force |
  Where-Object { $_.Name -in ".venv","__pycache__","node_modules","dist","baseline_code","backup","Archive" } |
  Remove-Item -Recurse -Force
Get-ChildItem $S -Recurse -File -Force -Filter ".env" | Remove-Item -Force
```

Secret scan (each line printed must be a placeholder or a variable name):
```powershell
Get-ChildItem $S -Recurse -File -Include *.py,*.js,*.jsx,*.json,*.txt,*.md,*.env*,*.yml |
  Select-String -Pattern "password\s*=|DB_PASSWORD\s*=|JWT_SECRET\s*=|secret\s*=|\$2b\$" |
  Select-Object Path, LineNumber, Line | Format-Table -AutoSize -Wrap
```

## C. Create and verify final ZIP (Anthony, 11/29)
| # | Step | Done |
|---|---|---|
| C1 | Create the ZIP (command below) | |
| C2 | ZIP opens: extract it to a new folder on a different machine if possible | |
| C3 | Code, docs and model included: `ids_model.joblib` is in the ZIP and loads (command below) | |
| C4 | No secrets: run the secret scan from step B3 on the extracted folder | |
| C5 | README start point is clear: `README_START_HERE.md` is at the top level of the ZIP | |

```powershell
Compress-Archive -Path "$S\*" -DestinationPath "$env:USERPROFILE\Desktop\CS512A_Distributed_IDS_Final.zip" -Force
```

Model loads from the package (from the extracted `04_ML_Model`, with a Python 3.12 venv and the pinned requirements):
```powershell
.\.venv\Scripts\python.exe -c "import joblib; m=joblib.load(r'04_ML_Model_deliverables\Model\ids_model.joblib'); print(type(m).__name__, m.n_features_in_)"
```
Expected: `RandomForestClassifier 12`

## D. Final project submission ready (Saif sign-off, 11/29)
| # | Requirement demonstrable | Evidence | Done |
|---|---|---|---|
| D1 | Front-end UI | Dashboard test 11/11 | |
| D2 | At least 2 back-end modules, one ML | End-to-end test | |
| D3 | Database | DB REST test 12/12 | |
| D4 | Pub/Sub messaging | Alert integration test | |
| D5 | REST between modules | DB REST test 12/12 | |
| D6 | Patterns explained (where / why) | Architecture document section 4 | |
| D7 | Circuit Breaker | Circuit Breaker test 11/11 | |
| D8 | JWT + hashed passwords | JWT test 14/14 | |
| D9 | ZIP verified (section C) | Anthony | |

## E. Full presentation dry run (team, 12/01)
| # | Step | Done |
|---|---|---|
| E1 | Start from a clean shutdown (runbook CLEAN SHUTDOWN), then start every service in order | |
| E2 | Pre-flight reads 2 / 2 / 1; breaker CLOSED | |
| E3 | Run the whole deck with the timer; each presenter reads from the slide notes | |
| E4 | Demo: each member runs their own part (demo slide); time it | |
| E5 | Practise the Circuit Breaker step twice: stop Tab F, wait for OPEN, restart, wait for CLOSED | |
| E6 | Rehearse the 4 likely questions in the deck's backup notes | |
| E7 | Backup screenshots ready in a second window | |
| E8 | Agree who answers which kind of question (ML: Anthony; DB, consistency, dashboard: Lawson; architecture, security, failure handling: Saif) | |
| E9 | Re-run the Circuit Breaker test for fresh timing numbers (`10_Testing\Circuit_Breaker_Tests\test_circuit_breaker.py`) | |
