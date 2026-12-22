# 🎯 Linear Model Coefficient Challenge

Fit a linear model by hand, starting with one coefficient and adding another each level.

[**Play in your browser**](https://alicimo.github.io/manual_modelling_demo/)

The first visit downloads about 41 MB for Python, Streamlit and the plotting libraries. The game runs in your tab using [stlite](https://stlite.net/browser/) and Pyodide. Refreshing the page starts a new game.

![Adjusting coefficients and the intercept moves blue predictions toward green targets. Reaching R² ≥ 0.95 unlocks the next level.](docs/gameplay.gif)

## Run Streamlit locally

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

## Preview and test the GitHub Pages version

From the repository root, stage the same two files that get published.

```bash
mkdir -p build/manual_modelling_demo
cp index.html app.py build/manual_modelling_demo/
uv run --locked python -m http.server --bind 127.0.0.1 --directory build 8000
```

Open <http://127.0.0.1:8000/manual_modelling_demo/>. The browser needs internet access to load stlite and its dependencies. Both versions use the same `app.py`. The browser uses stlite’s Streamlit and NumPy versions, with Plotly pinned in `index.html`.

After staging the files, run the Chromium test. It starts its own temporary server.

```bash
uv run --locked --group browser playwright install --only-shell chromium
uv run --locked --group browser python tests/browser.py
```

## Deployment

Choose **GitHub Actions** under **Settings → Pages → Build and deployment → Source**. Pull requests run both test suites. A push to `main` publishes the tested files after both suites pass. To publish again, run **Test and deploy to GitHub Pages** from the Actions tab on `main`.
