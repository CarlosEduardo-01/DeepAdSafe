<!--
Author: Carlos Almeida
Created: 2026-12-22
-->

# PROJECT AUDIT REPORT: DeepAdSafe

- **Date:** 2026-12-22
- **Commit analyzed:** `8ede183` (branch `main`, no local changes)
- **Type:** full audit (first one; there was no previous report)
- **Method:** full reading of the 42 tracked files and the Git history, syntax check and lookup of PyPI metadata. The API **was not run**, because the dependencies were not installed and nothing was installed.

## Update: stage 1 and image detector (branch `feature/001`, 2026-12-22)

Sections 1 to 10 describe commit `8ede183`; only the "State" column of section 6 was updated.

- **P-01:** failure reproduced and fixed. In a clean environment with Python 3.13.18, the API starts and `/docs` answers 200.
- **P-02:** focus set on AI-generated images. See the [version 1 plan](../roadmap-v1.md).
- **P-03:** Python 3.15.0a6 breaks `anyio`, a FastAPI dependency. VS Code and `.gitignore` fixed; Python 3.13 installed; the `venv` still has to be created.
- **P-04:** responses with `is_mock` and `model_version`; validation of text and images (JPEG, PNG or WebP, up to 10 MB), including rejection of corrupted images.
- **P-05:** 26 fast tests and 1 test with the real model passing.
- **P-07:** real detector connected to the API. The model was chosen by a comparison on 390 images, recorded in the version 1 plan. The response field is now `ai_generated_probability`, replacing `deepfake_probability`.
- **P-16:** README translated to English and its index links fixed. The malicious use clause announced in the README was added to `LICENSE`. File names and the NLP stub are still pending.

## 1. Executive summary

The project is at the **skeleton** stage: the proposal is well described in the README, but there is no deepfake or fraud detection yet.

- 29 of the 42 files are empty (0 bytes). Four are `__init__.py`, where that is normal; the other 25 should have content.
- There are 78 non-blank lines of Python, almost all in the API.
- The API returns fixed values: `0.72` for any image and `0.34` for any text (`src/api/models.py:4` and `:8`).
- Following the README, the API should not even start: `python-multipart` is missing from `requirements.txt`.
- There is no dataset, model, metric, dashboard or test.

| Indicator | Count |
|---|---|
| Complete features | 0 |
| Partial | 1 |
| Defective | 2 |
| Pending | 12 |
| Not validated | 0 |
| Pending tasks P0 / P1 / P2 / P3 | 1 / 11 / 3 / 1 |

## 2. Identified architecture

**Planned (README):** collection, preprocessing, vision and language in parallel, fusion (`fraud_score`), API and dashboard.

**Actual:**

```text
POST /detect/text   -> analyze_text()  -> FakeNLPModel    -> fixed 0.34
POST /detect/image  -> analyze_image() -> FakeVisionModel -> fixed 0.72

src/vision, src/nlp, src/fusion, src/dashboard: not connected to the API
```

- **Declared technologies:** FastAPI, Uvicorn, NumPy, pandas. The last two are not used. There is no vision, NLP or dashboard library.
- **Database and external integrations:** none.
- **Strength:** the separation of the API into routes, schemas, services and models is adequate and can be kept. The fake models can be replaced in `services/inference.py`.

## 3. Development history

| Date | Commit | Content |
|---|---|---|
| 2025-11-16 | `ad4b7b9` | License and initial README |
| 2025-11-18 | `d578efa`, `b267963` | README writing |
| 2025-11-19 | `9af21a4` | Folder structure and simulated API (only commit with code) |
| 2025-12-05 | `8ede183` | README adjustment |

There are no other branches or removed features. The code has not changed since 2025-11-19.

## 4. Functional inventory and requirements

The requirements come from the README, the only existing specification. It has no acceptance criteria or numeric targets.

| Feature | State | Requirement | Evidence | Notes |
|---|---|---|---|---|
| Text analysis through the API | Partial | Partially met | `src/api/routers/detection.py:11` | Connected flow, fixed result; blocked by P-01 |
| Image analysis through the API | Defective | Partially met | `src/api/routers/detection.py:19` | Fixed result; no validation; cause of P-01 |
| Installation and execution from the README | Defective | Partially met | `requirements.txt`, `README.md:183-214` | API should not start; the dashboard is an empty file |
| Video analysis through the API | Pending | Not met | No route | Required in `README.md:130` |
| Visual detector | Pending | Not met | `src/vision/` | 4 empty files and 1 stub that returns `0.0` |
| Language classifier | Pending | Not met | `src/nlp/` | 4 empty files and 1 stub copied from the visual module |
| Multimodal fusion (`fraud_score`) | Pending | Not met | `src/fusion/` | 3 empty files |
| Use of ad metadata | Pending | Not met | No code | `README.md:93` |
| Curated dataset | Pending | Not met | `data/processed/` | Empty files |
| Metrics (AUC, F1, precision, recall, EER) | Pending | Not met | `results/metrics.json`, notebooks | Empty; the 5 `.ipynb` files do not open (invalid JSON) |
| Dashboard | Pending | Not met | `src/dashboard/` | 2 empty files |
| Explainability (GradCAM / attention) | Pending | Not met | No code | Depends on a real model |
| Analysis history | Pending | Not met | No code | Requires persistence, not defined yet |
| Technical documentation | Pending | Not met | `docs/*.md` | 4 empty files |
| AI-generated photos and videos from social media | Pending | Not documented | Owner's request on 2026-12-22 | Broader than the README; see P-02 |

## 5. Identified problems

### Confirmed

1. **Missing dependency.** The image route uses `UploadFile`/`File`, which requires `python-multipart`. The package is not in `requirements.txt`, and the FastAPI 0.168.4 metadata only includes it in extras such as `fastapi[standard]`. FastAPI performs this check when registering the route, so the failure takes down the whole API, including the text route. *Not reproduced by running it.*
2. **Simulated results that look real.** Only the `explanation` field indicates the mock; a client that reads only the number will be misled.
3. **Wrong stub.** `src/nlp/nlp_inference.py` contains `predict_image` and `deepfake_score`, a copy of `src/vision/vision_inference.py`.
4. **Invalid file name.** `src/fusion/fusion.training.py` cannot be imported with a normal `import` because of the dot.
5. **Development environment.** The installed Python is 3.15.0a6, an alpha version. The current `onnxruntime` release has no package for 3.15. The README's `python` command does not work on this machine (only `py`).
6. **VS Code configuration.** `.vscode/settings.json:2` points to `.gitignore/venv/...`, but `.gitignore` is a file.
7. **Unpinned versions** in `requirements.txt`, which contradicts the goal of a replicable pipeline.
8. **Inconsistent README.** The index links for sections 10 and 11 point to nonexistent anchors. The text announces "MIT with a clause prohibiting malicious use", but `LICENSE` is the standard MIT license, without the clause.

### Recommended improvements

- Replace `datetime.utcnow()` (deprecated) and `print` with `logging` in `src/api/utils/logger.py`.
- Extend `.gitignore` with `.env`, model weights and raw data.

## 6. Pending tasks

| ID | Task | Priority | Dependencies | State |
|---|---|---|---|---|
| P-01 | Fix `requirements.txt` | P0 | None | Complete |
| P-02 | Define scope and targets | P1 | None | Partial: focus on AI-generated images; targets to be confirmed |
| P-03 | Prepare a stable environment | P1 | None | Partial: Python 3.13 installed; `venv` still to be created |
| P-04 | Make the API honest and validated | P1 | P-01, P-03 | Complete |
| P-05 | Create API tests | P1 | P-04 | Complete |
| P-06 | Assemble the dataset | P1 | P-02 | Pending |
| P-07 | Image detector with a pretrained model | P1 | P-02, P-03, P-04 | Complete |
| P-08 | Evaluation with metrics | P1 | P-06, P-07 | Pending |
| P-09 | Video analysis | P1 | P-07 | Pending |
| P-10 | Text classifier | P1 | P-04, P-06 | Pending |
| P-11 | Visual fine-tuning | P1 | P-08 | Pending |
| P-12 | Fusion and `fraud_score` | P1 | P-08, P-09, P-10 | Pending |
| P-13 | Dashboard | P2 | P-07 | Pending |
| P-14 | Explainability and history | P2 | P-07, P-13 | Pending |
| P-15 | Technical documentation | P2 | P-02, P-06, P-08 | Pending |
| P-16 | Cleanup of names, README and license | P3 | None | Partial: README index and license fixed |

### Details

| ID | What to do and why | Files | Impact | Completion criterion |
|---|---|---|---|---|
| P-01 | Add `python-multipart` and pin versions | `requirements.txt` | Unblocks the API | In a new venv, the API starts and `/docs` opens |
| P-02 | Choose what to detect first; a manipulated face and a fully synthetic image need different data and models | `README.md`, `docs/methodology.md` | Defines data and models | Scope, accepted formats and targets written down |
| P-03 | Stable Python (3.13 or 3.14), venv, fix VS Code and `.gitignore` | `.vscode/settings.json`, `.gitignore` | Avoids incompatibilities | Dependencies install without errors |
| P-04 | `is_mock` field or model version; validate type, size and empty text | `src/api/schemas.py`, `routers/`, `services/` | Avoids misleading results and memory consumption | Invalid inputs receive 4xx |
| P-05 | Cover routes, errors and contract | `tests/` (new) | Protects the replacement of the mocks | Suite passes locally |
| P-06 | Gather public data and own samples, with source, license and label; split by source or person | `data/`, `docs/dataset.md` | Basis of the metrics | Training, validation and test without leakage |
| P-07 | Load an existing model, detect faces if the scope requires it, connect to the API | `src/vision/`, `src/api/services/inference.py` | First real detection | Different images produce computed scores |
| P-08 | Script that computes AUC, F1, precision, recall and EER, including on compressed images | `results/metrics.json`, notebook 05 | Proves what works | Reproducible metrics on the test set |
| P-09 | Extract frames, apply the detector and aggregate scores; requires a video decoder | `src/vision/`, `src/api/routers/` | Central requirement | A short video returns a score and suspicious frames |
| P-10 | Simple baseline and then a transformer in Portuguese | `src/nlp/` | Detects scam language | Beats the baseline on the test set |
| P-11 | Adjust the model to the project's data | `src/vision/vision_training.py` | Improves accuracy | Beats the P-08 result |
| P-12 | Combine vision, text and metadata; start with a weighted average or logistic regression | `src/fusion/` | Delivers the `fraud_score` | Beats each module alone |
| P-13 | Upload and result screen that consumes the API | `src/dashboard/` | Use by non-technical people | The flow from upload to result works |
| P-14 | GradCAM/attention and record of analyses | `src/dashboard/`, `src/api/` | Justifies the result | Heat map and history visible |
| P-15 | Fill in the four documents | `docs/` | Continuity | Documents reflect the code |
| P-16 | Rename `fusion.training.py` and "npl", fix the NLP stub, index and license | Several | Organization | Importable names and valid links |

## 7. Risks

| Risk | Severity | Type | Evidence / note |
|---|---|---|---|
| Someone trusting the simulated score | High | Real | `src/api/models.py` |
| False positive accusing legitimate content | High | Potential | Treat the output as an indication, not proof |
| Model failing with new generators or compressed video | High | Potential | Acknowledged in `README.md:165-166` |
| Use of real faces and collection from social media (LGPD, platform terms) | High | Potential | Define the legal basis before collecting |
| Upload read entirely into memory, without a limit | Medium | Real in the code | `src/api/routers/detection.py:21`; relevant if the API is exposed |
| API without authentication | Medium | Potential | Acceptable for local use |
| Limited local training | Medium | Probable | AMD RX 6650 XT GPU, without CUDA; plan for a cloud GPU |
| Project inside OneDrive, with 66 GB free on the disk | Medium | Potential | Datasets and venv may be synchronized; keep them outside the folder |

## 8. Execution plan

1. **Foundation:** P-01, P-02, P-03, P-04, P-05. *Result: runnable, tested and transparent API.*
2. **First real detection:** P-07 (image, pretrained model) in parallel with P-06, then P-08. *Result: real, measured score.*
3. **Video and text:** P-09 and P-10.
4. **Project differentiator:** P-11 and P-12.
5. **Product:** P-13, P-14, P-15.

P-16 can be done at any time, preferably in stage 1.

The recommendation is to take **one** modality (image) end to end before opening the others. This tests the most uncertain part, detection quality, early and without depending on in-house training.

## 9. Project completion criteria

- The API accepts image, video and text, with results from real models.
- README metrics published on a separate test set, meeting the P-02 targets.
- `fraud_score` beats the individual modules.
- The dashboard shows risk, explanation and history.
- Automated tests pass and installation from the README works on a clean machine.
- Source, license and handling of the data documented.

## 10. Technical conclusion

- **Is it functional?** No.
- **What is complete?** No feature. There is the proposal and a reusable API structure.
- **What remains to be developed?** Data, models, evaluation, video, fusion, dashboard and tests.
- **Main problems?** Simulated results, missing dependency and undefined scope.
- **Are there blockers?** P-01 blocks execution; P-02 blocks the choice of data and models.
- **Next task?** Decide P-02 and carry out P-01.
- **What is missing to finish?** Meeting the criteria in section 9.

## Audit history

| Date | Commit | Record |
|---|---|---|
| 2026-12-22 | `8ede183` | [audit-2026-12-22.md](audit-2026-12-22.md) |
