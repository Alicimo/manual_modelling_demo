# 🎯 Linear Model Coefficient Challenge

Fit a linear model by hand, starting with one coefficient and adding another each level.

![Adjusting coefficients and the intercept moves blue predictions toward green targets. Reaching R² ≥ 0.95 unlocks the next level.](docs/gameplay.gif)

## Getting started

You'll need [uv](https://docs.astral.sh/uv/) and Python 3.13 or newer.

```bash
git clone https://github.com/Alicimo/manual_modelling_demo.git
cd manual_modelling_demo
uv sync --locked
uv run --locked streamlit run app.py
```

Open the URL printed by Streamlit, usually <http://localhost:8501>.

## How to play

1. Adjust the coefficients (−5 to 5) and intercept (−3 to 3).
2. Move the blue predictions closer to the green targets. Shorter red lines mean smaller errors.
3. Select **Next Level** once your unrounded score reaches **R² ≥ 0.95**.

## Understanding R²

A perfect fit scores 1. A score of 0 means your model has the same total squared error as always predicting the mean. Negative scores mean it does worse, with no lower bound.

## Running tests

```bash
uv run --locked python -m unittest
```
