"""Recompute the baseline metrics quoted in lab1 and lab2.

Downloads Wine Quality from UCI, applies the shared split from the lab
descriptions and prints the scores of the reference models:
linear regression (lab 1) and logistic regression at threshold 0.5 (lab 2).

Usage: python tools/baselines.py
"""
import io
import urllib.request
import zipfile

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

WINE_URL = "https://archive.ics.uci.edu/static/public/186/wine+quality.zip"
RANDOM_STATE = 42


def load_wine() -> pd.DataFrame:
    raw = urllib.request.urlopen(WINE_URL).read()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        red = pd.read_csv(z.open("winequality-red.csv"), sep=";")
        white = pd.read_csv(z.open("winequality-white.csv"), sep=";")
    red["is_red"] = 1
    white["is_red"] = 0
    return pd.concat([red, white], ignore_index=True)


def main() -> None:
    wine = load_wine().drop_duplicates()
    X = wine.drop(columns="quality")

    # Lab 1: regression on quality
    y = wine["quality"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE)
    pred = make_pipeline(StandardScaler(), LinearRegression()).fit(X_tr, y_tr).predict(X_te)
    print(f"Lab 1 | mean predictor     R2 = {r2_score(y_te, np.full(len(y_te), y_tr.mean())):.3f}")
    print(f"Lab 1 | linear regression  R2 = {r2_score(y_te, pred):.3f}  MAE = {mean_absolute_error(y_te, pred):.3f}")

    # Lab 2: classification premium = quality >= 7
    y = (wine["quality"] >= 7).astype(int)
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )
    pred = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_tr, y_tr).predict(X_te)
    print(f"Lab 2 | always 'not premium' accuracy = {accuracy_score(y_te, np.zeros_like(y_te)):.3f}")
    print(f"Lab 2 | logistic regression  F1 = {f1_score(y_te, pred):.3f}  accuracy = {accuracy_score(y_te, pred):.3f}")


if __name__ == "__main__":
    main()
