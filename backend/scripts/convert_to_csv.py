import json
import pandas as pd
import re
import os

# ============================================================
# convert_to_csv.py
# Input : data/raw/synthetic_labeled.json
# Output: data/raw/synthetic_final.csv
# ============================================================

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
input_path = os.path.join(BASE_DIR, "data", "raw", "synthetic_labeled.json")
output_path = os.path.join(BASE_DIR, "data", "raw", "synthetic_final.csv")

with open(input_path, "r", encoding="utf-8") as f:
    data = json.load(f)

records = []
for item in data:
    records.append({
        "text":         item["text"],
        "kategori":     item["kategori"],
        "prioritas":    item["prioritas"],
        "text_cleaned": clean_text(item["text"]),
        "sumber":       "sintetis",          # ← penanda asal data
    })

df = pd.DataFrame(records)
os.makedirs(os.path.dirname(output_path), exist_ok=True)

print("Category distribution:")
print(df["kategori"].value_counts())
print("\nPriority distribution:")
print(df["prioritas"].value_counts())

assert df["kategori"].nunique() >= 2, "Category data must contain at least two classes."
assert df["prioritas"].nunique() >= 2, "Priority data must contain at least two classes."

df.to_csv(output_path, index=False)
print(f"\nWrote {len(df)} synthetic examples: {output_path}")