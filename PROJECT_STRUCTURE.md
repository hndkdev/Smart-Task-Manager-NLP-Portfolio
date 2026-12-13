# Project Structure

This is the sanitized portfolio copy. It includes application code and scripts for a synthetic-only demo, but not the thesis survey, processed research datasets, trained models, database, environment files, or virtual environments.

```text
smart-task-manager-nlp-portfolio/
├── .gitignore
├── README.md
├── ARCHITECTURE.md
├── PROJECT_STRUCTURE.md
├── backend/
│   ├── app/
│   │   ├── api/v1/       Authentication, task, and NLP routes
│   │   ├── core/         Text preprocessing and model inference
│   │   ├── db/           SQLAlchemy models and SQLite session
│   ├── scripts/
│   │   ├── generate_dataset.py
│   │   ├── convert_to_csv.py
│   │   └── train_model.py
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── login.html
    └── assets/
        ├── css/style.css
        └── js/app.js
```

The generated synthetic data, trained demo models, and SQLite database are created locally when needed and remain ignored by Git. Survey-specific conversion, merging, and research evaluation scripts were deliberately omitted from this public-facing copy.
