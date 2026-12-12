<sub>[Foundations](README.md)</sub>

# 🤖 Machine learning for traders (without fooling yourself)

ML is powerful and dangerous in finance: markets are noisy, data is limited, and the future doesn't look like the past. The skill isn't fancy models, it's **validation**.

---

## The core problem: signal-to-noise

In image recognition the signal is strong. In returns, the predictable part is tiny (an R² of 1% can be valuable). Flexible models will happily memorise noise.

## Bias–variance trade-off

- **High bias:** too simple, misses real structure (underfit).
- **High variance:** too flexible, fits noise (overfit).
- Finance usually punishes variance more, so prefer simple, regularised models.

📘 [Lesson 08 · Least squares vs kNN](https://hft.md/learn/least-squares-vs-knn/) · [Lesson 09 · Bias–variance](https://hft.md/learn/bias-variance/)

## Regularisation

Ridge (L2) shrinks coefficients toward zero; Lasso (L1) sets many exactly to zero (feature selection). Both trade a little bias for a lot less variance.

📘 [Lesson 11 · Ridge & Lasso](https://hft.md/learn/regularization/) · [Ridge](https://hft.md/formulas/regression/ridge/) · [Lasso](https://hft.md/formulas/regression/lasso/)

## PCA

Finds the few directions that explain most of the variation in many correlated series (e.g. the “market”, “sector” and “rates” factors behind hundreds of stocks). Used in [statistical arbitrage](../strategies/equities/pca-statistical-arbitrage.md), yield-curve modelling and risk models.

📘 [Lesson 12 · PCA (3D)](https://hft.md/learn/pca/)

## Validation done right

| ❌ Wrong | ✅ Right |
|---|---|
| Random K-fold cross-validation on time series | **Walk-forward** or **purged, embargoed** CV |
| Features computed with future data (full-sample z-scores) | Expanding/rolling windows only |
| Tuning on the test set, then reporting it | Separate train / validation / untouched test |
| Labels overlapping across train and test | Purge overlapping samples + embargo |
| Reporting accuracy | Report **after-cost** P&L, Sharpe, turnover |


[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Teach%20me%20walk-forward%20validation%20and%20purged%20k-fold%20cross-validation%20for%20a%20machine-learning%20trading%20model.%20Explain%20why%20random%20K-fold%20leaks%20information%20on%20time%20series%2C%20then%20write%20Python%20%28scikit-learn%20%2B%20pandas%29%20that%20does%20a%20walk-forward%20evaluation%20of%20a%20ridge%20regression%20predicting%20next-week%20returns%20from%205%20lagged%20features%2C%20reporting%20out-of-sample%20Sharpe%20after%2010%20bps%20costs.)

## A sane ML research loop

1. Start with a **baseline** that has no ML (e.g. a simple momentum rule).
2. Add features one family at a time; each must have an economic story.
3. Use a regularised linear model first. Try trees/boosting only if linear clearly works.
4. Walk-forward, after costs, vs the baseline. If ML doesn't beat the baseline out of sample, keep the baseline.

## Further reading

- López de Prado, *Advances in Financial Machine Learning* (Wiley, 2018)
- Jansen, *Machine Learning for Algorithmic Trading* (Packt, 2nd ed. 2020)
- More in [books](../learn/books.md) and on the [hft.md Quant shelf](https://hft.md/quant-books/)

---

**Next:** [🎢 Options maths →](options-math.md)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/foundations/machine-learning.md) · [日本語](../ja/foundations/machine-learning.md)</sub>

</div>
