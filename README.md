# Quant Trading

Research, replay and compare systematic trading strategies on historical market data. The platform combines wallet selection, paper execution, risk analysis and a private dashboard. The research tools do not place live orders.

[Paper engine](p23/README.md) · [Architecture](P23-ARCHITEKTUR.md) · [Private dashboard](gateway/README.md) · [Learning map](learning-map/README.md) · [日本語の教材](README.ja.md)

## Choose a starting point

| Goal | Start here |
| --- | --- |
| Understand the reference strategy and its controls | [P21 study](code/P21.md) |
| Review wallet limits, drawdown controls and walk-forward selection | [P22 study](code/P22.md) |
| Replay the archive and compare six paper accounts | [P23 engine](p23/README.md) |
| Run a local interface build | [Dashboard source](gateway/ui/) |
| Check research assumptions | [Backtesting checklist](backtesting/checklist.md) and [risk management](risk/README.md) |

## Run a local paper comparison

Use Python 3.11 in a virtual environment. The commands below use PowerShell and keep market data outside the checkout. Allow about 10 GB for the first 30 days plus space for temporary files. Start with a shorter period if disk space is limited. Use the same day count for each command.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r p23/requirements.txt
$env:P23_INPUTS = Join-Path $env:LOCALAPPDATA 'quant-p23/archive-v1'
python -B -m p23 fetch --root $env:P23_INPUTS --days 30
python -B -m p23 ingest --root $env:P23_INPUTS --days 30
python -B -m p23 paper --root $env:P23_INPUTS --days 30
```

Only `fetch` needs network access after installation. It downloads the pinned archive and funding data. The importer validates each UTC day and ranks wallets using completed prior days. A repeated import checks the existing records and resumes from the first missing day.

The comparison runs three rules at two starting balances, €180 and €200. It values the initial capital in USD once and includes fees, slippage and funding. Server costs are zero for these scenarios. The historical control accounts retain their original capital and operating costs.

## Verify results

```powershell
python -B -m unittest -v p23.test_archive
python -B -m p23 dashboard --root $env:P23_INPUTS --days 30
```

The regression suite uses the first nine real days and adds a monthly check when 30 days are available. The dashboard command rebuilds reference accounts from the raw archive and writes an aggregate report to `reports/dashboard.json` only after the comparison passes. The authenticated gateway reads that directory through `P23_REPORT_DIR`. Keep raw files, reports, credentials and wallet data out of Git.

Compare runs over identical UTC windows and cost assumptions. Keep the 365-day archive, separately funded 27-day extension and forward studies separate. Missing prices during an open position leave the full minute drawdown unknown. Historical performance does not establish future returns.

## Build the dashboard

With Node.js 22.12 or later and npm installed, run the following from the repository root.

```sh
cd gateway/ui
npm ci
npm run build
```

This builds the static interface locally. See the [gateway guide](gateway/README.md) for private access and the [architecture notes](P23-ARCHITEKTUR.md) for service boundaries. The full integration check in [check_p23.py](check_p23.py) also requires Docker Compose and the gateway's Python dependencies.

## Study material and licensing

The [strategy catalogue](strategies/README.md), [foundations](foundations/README.md), [example backtests](code/README.md) and [glossary](glossary.md) are companion learning resources. The [Japanese edition](README.ja.md) covers the learning material.

Adapted from educational material by [RitOnchain](https://x.com/RitOnchain) and [MAXdeg0](https://x.com/MAXdeg0). This project adds the paper trading platform, archive studies and private dashboard, and reorganizes the documentation. See [LICENSE](LICENSE) for the MIT and CC BY 4.0 terms and [DISCLAIMER.md](DISCLAIMER.md) for limitations.
