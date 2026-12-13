# Architecture

This portfolio copy contains the application code and a synthetic-only model demo. It does not contain the thesis survey, processed research data, research-trained models, or local database.

## Request flow

```text
Browser (HTML/CSS/JavaScript)
        │ HTTP requests
        ▼
FastAPI routes
   ├── auth routes
   ├── task CRUD routes
   └── prediction / health / model-info routes
        │
        ├── Indonesian text preprocessing (Sastrawi)
        ├── TF-IDF + SVM category model
        ├── TF-IDF + SVM priority model
        └── SQLAlchemy → local SQLite database
```

## Demo model lifecycle

1. `backend/scripts/generate_dataset.py` creates template-based synthetic examples with a fixed random seed.
2. `backend/scripts/convert_to_csv.py` writes the examples with a `sumber` field set to `sintetis`.
3. `backend/scripts/train_model.py` validates that every row has that source marker, preprocesses the text, trains two TF-IDF + linear SVM pipelines, and saves the model files locally.
4. The API loads those local model files when the inference module is imported.

The synthetic generator encodes its own templates and labels. Therefore, holdout metrics are only a technical smoke check on this generated data; they do not establish generalization or represent thesis results.

## Local-only files

The following paths are intentionally ignored by Git:

- `backend/data/` — generated demo data and any local datasets
- `backend/models/` — trained model artifacts
- `backend/*.db` — local task/user database
- virtual environments and `.env` files

Never place survey data or derived research outputs in the public copy. `.gitignore` does not remove files from existing commits.

## Prototype security note

The authentication, session, and CORS configuration were designed for a prototype. Run locally with dummy data only; review and harden these components before any deployment or use with real accounts.
