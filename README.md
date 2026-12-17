# Swiss Mid-Cap Deep Dive – [Company]

![tests](https://github.com/jacobwolff05-ops/-company-deep-dive/actions/workflows/tests.yml/badge.svg)

Independent student project analysing one Swiss small/mid cap from six perspectives:
equity research, credit, strategic options, pension-fund risk, governance/AML and private-client advice.
This repository contains the Python part: portfolio risk for a (fictional) Swiss pension fund and a sanctions-screening process.

> Student project based on public information. Not investment advice. All pension funds, clients and test names are fictional.

## Results
- [Key result 1, e.g. a 0.5% position contributes x.x% of total portfolio risk]
- [Key result 2, e.g. the funding ratio stays above 100% in all stress scenarios except ...]
- Full report: [link to PDF] · Excel model: [link]

## Project structure
```
swiss-midcap-deep-dive/
├── config.py                 <- ALL settings: data source, tickers, weights, scenarios, lists
├── requirements.txt          <- Python packages
├── model/                    <- put your Excel model here (notebook 02 reads its Outputs sheet)
├── data/
│   ├── raw/                  <- your downloaded prices (not uploaded to GitHub)
│   │   └── prices_TEMPLATE.csv
│   ├── processed/            <- monthly returns created by notebook 01
│   └── test/                 <- FICTIONAL test names and a FICTIONAL test sanctions list
├── notebooks/
│   ├── 01_data.ipynb         <- load prices, monthly returns, data check
│   ├── 02_portfolio_risk.ipynb  <- risk, compliance, stress tests (report chapter 4)
│   └── 03_screening.ipynb    <- sanctions screening and log (report chapter 5)
├── src/                      <- reusable functions used by the notebooks
│   ├── data.py, risk.py, screening.py, model_io.py, charts.py
├── tests/                    <- automated checks of the risk and screening logic (pytest)
└── outputs/                  <- risk_results.xlsx, screening_log.xlsx, figures/*.png
```

## How to run (step by step)
1. Install Python, e.g. via [Anaconda](https://www.anaconda.com/download) (includes Jupyter).
2. Open a terminal (Anaconda Prompt on Windows) in this folder and install the packages:
   `pip install -r requirements.txt`
3. Start Jupyter: `jupyter lab` (or open the folder in VS Code with the Jupyter extension).
4. Run `notebooks/01_data.ipynb`, then `02_portfolio_risk.ipynb`, then `03_screening.ipynb` – each cell with `Shift + Enter`.
5. Everything first runs on **demo data**. When it works, edit `config.py`:
   set `USE_DEMO_DATA = False`, choose your data source, fill in the tickers and your names list.

## Tests
`pytest` checks the core logic: weights add up to 100%, risk contributions sum to total volatility, stress-test arithmetic, BVV2 and single-position limit checks, that missing data is never treated as a 0% return, and the name matching (umlauts, word order, legal forms). On every push, GitHub Actions runs the tests and all three notebooks on demo data (badge above).

## Method
- Data: monthly returns of index proxies and the company share, [start]–[end], source: [Yahoo Finance / SIX / university terminal].
- Risk: covariance-based risk contributions, historical Value at Risk and expected shortfall (95%), maximum drawdown, tracking error vs. the strategy benchmark.
- Compliance: bandwidths from the (fictional) investment regulation, the BVV2 Art. 55 category limits and the single-company limit (Art. 54a).
- Stress tests: instantaneous shocks per asset class (see `config.py`), impact on the funding ratio.
- Screening: name normalisation, fuzzy matching (token-sort ratio) with a review threshold; human review of every potential hit.

## Data and licences
Price data is not included because of licence terms. The files in `data/test/` are invented for testing and are **not** real sanctions data.

## Author
[Your name] · [University] · [LinkedIn] · [email]
