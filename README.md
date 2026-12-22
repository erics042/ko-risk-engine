# Knock-out Risk Engine

How likely is a knock-out certificate (turbo) to be knocked out within the next 1, 5 or 21 trading days? The engine compares the standard barrier-hitting formula with a model trained on historical Nasdaq-100 prices and shows where the formula misjudges the risk.

**Status:** first version (December 2026), work in progress.

## Result

The barrier formula clearly underestimates knock-out risk for distant barriers, most of all in calm markets: where it predicts about 2 % over 21 days, certificates were actually knocked out in about 9 % of cases. On unseen years (2023 onwards), a logistic regression lowers the Brier score from 0.1107 to 0.1092 and almost removes the underestimation in calm periods.

![Calibration of the barrier formula](docs/kalibrierung.png)

Points above the diagonal mean that knock-outs happened more often than the formula predicted.

## Data

- Nasdaq-100 since 2015 with point-in-time membership, including stocks that have since left the index (to avoid survivorship bias)
- Daily prices from Yahoo Finance and EODHD, VXN and VIX from FRED
- The data is not included in this repository. EODHD is a paid source.

## Usage

Requirements: [uv](https://docs.astral.sh/uv/) and a `.env` file in the project folder with `SEC_USER_AGENT` and `EODHD_API`.

```
uv sync
uv run python src/ko_test/daten/pipeline.py     # download and prepare the data
uv run python src/ko_test/auswertung.py         # evaluation table for the formula
uv run python src/ko_test/modelle/training.py   # train the model
uv run python src/ko_test/console.py            # enter a certificate, get knock-out probabilities
uv run pytest                                   # tests
```

The code and the console output are in German.

## Limitations

- Daily data: high and low only approximate the price the issuer actually monitors.
- The test period from 2023 has few high-volatility days, so results for turbulent markets are uncertain.
- Earnings dates are not included yet.
- FOX, FOXA and LSXMA are missing (about 1.5 % of the data).

## Next steps

Walk-forward validation year by year, LightGBM, earnings dates and trend as features, portfolio view with stress scenarios.
