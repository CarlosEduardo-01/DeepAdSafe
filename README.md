# DeepAdSafe: Fraud Detection in Ads with Deepfakes

## Work in Progress

## Summary
The spread of deepfakes in paid ads has turned online scams into a growing problem.  
This project proposes a multimodal system capable of identifying audiovisual manipulation and the linguistic patterns used in fraudulent ads.

---

## Table of Contents
- [Summary](#summary)
- [1. Motivation](#1-motivation)
- [2. Objectives](#2-objectives)
- [3. Theoretical Background](#3-theoretical-background)
  - [3.1 Deepfakes](#31-deepfakes)
  - [3.2 Natural Language](#32-natural-language)
  - [3.3 Multimodal Fusion](#33-multimodal-fusion)
- [4. Methodology](#4-methodology)
- [5. Architecture](#5-architecture)
  - [5.1 Visual Module](#51-visual-module)
  - [5.2 Language Module](#52-language-module)
  - [5.3 Prediction Fusion](#53-prediction-fusion)
  - [5.4 API](#54-api)
  - [5.5 Dashboard](#55-dashboard)
- [6. Experiments](#6-experiments)
- [7. Expected Results](#7-expected-results)
- [8. Limitations](#8-limitations)
- [9. Ethics](#9-ethics)
- [10. How to Run](#10-how-to-run)
  - [10.1 Clone the repository](#101-clone-the-repository)
  - [10.2 Create a virtual environment](#102-create-a-virtual-environment)
  - [10.3 Install dependencies](#103-install-dependencies)
  - [10.4 Run the API](#104-run-the-api)
  - [10.5 Run the dashboard](#105-run-the-dashboard)
- [11. License](#11-license)
- [Contributions](#contributions)

---


---

# 1. Motivation
Deepfakes have made scams cheaper to create.  
Ordinary users cannot tell real from fake.  
Platforms are slow to act.  
Criminals use the faces of public figures to gain credibility.

This project investigates this scenario from a technical standpoint and proposes a structured detection mechanism.

---

# 2. Objectives

### General Objective
Develop a complete pipeline for the automatic detection of fraudulent ads generated with deepfakes.

### Specific Objectives
- Create a curated dataset of real ads and deepfakes.  
- Implement a visual manipulation detector.  
- Develop a linguistic classifier based on fraud patterns.  
- Integrate multimodal predictions.  
- Provide an API and a dashboard.  
- Document scientific metrics.

---

# 3. Theoretical Background

## 3.1 Deepfakes
Detection based on:
- microexpressions  
- lighting inconsistencies  
- lip synchronization  
- compression artifacts  

Models used as baseline: XceptionNet, EfficientNet, Vision Transformers.

## 3.2 Natural Language
Classic scam patterns:
- quick gains  
- urgency  
- false authority  
- emotional persuasion  

Models used: BERT, DistilBERT and variants.

## 3.3 Multimodal Fusion
Combination of:
- visual analysis  
- textual analysis  
- ad metadata  

---

# 4. Methodology

General pipeline:

- Collection of ads and deepfakes

- Audiovisual preprocessing

- Visual feature extraction

- Linguistic feature extraction

- Multimodal classification

- Risk score

- API + Dashboard

  
---

# 5. Architecture

## 5.1 Visual Module
Detector based on pretrained networks, fine-tuned on the created dataset.

## 5.2 Language Module
Deceptive speech classifier using transformers.

## 5.3 Prediction Fusion
Integrating model that produces a `fraud_score`.

## 5.4 API
REST endpoints for submitting videos, images and texts.

## 5.5 Dashboard
Interface for:
- risk level visualization  
- explainability (GradCAM / attention)  
- history of analyzed ads  

---

# 6. Experiments

Metrics to be evaluated:
- AUC  
- F1-score  
- Precision  
- Recall  
- Equal Error Rate (EER)

The following will also be analyzed:
- impact of video compression  
- comparison between models  
- recurring errors  

---

# 7. Expected Results
- Effective deepfake detector for short videos.  
- Accurate text classifier.  
- Functional and replicable pipeline.  
- Tool applicable to digital security research.

---

# 8. Limitations
- Deepfakes evolve quickly.  
- Heavily compressed videos may reduce accuracy.  
- Platform algorithms change frequently.  

---

# 9. Ethics
This project follows:
- responsible use of data  
- anonymization  
- total prohibition of creating deepfakes for malicious purposes  
- focus on research and digital protection  

---


---

## 10. How to Run

### 10.1 Clone the repository
```bash
git clone https://github.com/CarlosEduardo-01/DeepAdSafe.git
cd DeepAdSafe
```

### 10.2 Create a virtual environment

```bash
# Linux / macOS
python3.13 -m venv venv
source venv/bin/activate

# Windows (PowerShell)
py -3.13 -m venv venv
venv\Scripts\activate
```

Use Python 3.13. Alpha or beta versions of Python may break the dependencies.

### 10.3 Install dependencies

```bash
pip install -r requirements.txt
```

### 10.4 Run the API

```bash
uvicorn src.api.main:app --reload
```

The interactive documentation is available at http://127.0.0.1:8000/docs.

On first run, the API downloads the detection model (about 781 MB).

> `/detect/image` uses a real model and indicates whether the image appears to be AI-generated. The score has not been calibrated yet: treat it as an indication, not as proof.
> `/detect/text` is still simulated (`is_mock: true`).

To run the tests:

```bash
pip install -r requirements-dev.txt
pytest             # fast tests, without downloading the model
pytest -m model    # tests with the real model
```

### 10.5 Run the dashboard

```bash
python src/dashboard/app.py
```

### 11. License

MIT — with a clause prohibiting malicious use.

### Contributions

 Pull requests are welcome as long as they:

- provide a theoretical reference;

- describe the methodology;

- provide reproducible results;

- present a technical justification.

### Contact / Author

Name: Carlos Eduardo Almeida do Nascimento

Email: cadueduvip01@gmail.com
