# Discovery

The private service observes public Bybit spot and linear markets with independent connections, storage and clock samples. No exchange keys or order routes. The fixed eight-coin universe uses BTC as a reference and the remaining seven as possible targets. This selection favors established liquid markets and cannot represent delisted instruments.

## Frozen protocol

At the first sample in each UTC minute, persist current features including signed liquidations (positive denotes liquidated longs), open interest, normalized eight-hour funding, basis, taker volume, top-ten depth imbalance and breadth. Minute differences require consecutive observations. Stress starts at a 30 bp absolute BTC move and trend at 10 bp. Each of the six registered rules chooses one eligible target by strongest trigger or smallest follower move, with a deterministic symbol tie break. Each rule has an 80-minute cooldown. Inspect discovery_rules.py for the fixed thresholds. A digest covers rules, accounting and input code. Preserve the existing volume and register any future change as a separate experiment.

Each strategy and each control starts with 100 USD. Entry uses the next observed book strictly after the decision. The control delays the same side and symbol by a reproducible 1–14 minutes using a hash of the rule and timestamp. This tests immediate versus delayed timing conditional on the signal. It cannot establish an advantage over all possible entries. Size is half available equity up to 50 USD rounded down to the lot step. Minimum size, visible depth, spread, a 1 bp surcharge per side, 5.5 bp taker fees and estimated funding apply. Fills are simulated using five-second snapshots. Extreme moves between samples and exact funding settlement can differ.

Only the 15-minute exit updates the accounts. Other checkpoints at 1, 5, 30 and 60 minutes are counterfactual. Gross uses mid prices. Trading net deducts execution and funding. Balances include 12 USD annual overhead per book. Drawdowns use closed trading results. Intratrade adverse excursion uses sampled mid prices. Expired fills and gaps over 15 seconds produce missing observations. Missing outcomes can bias results. Rankings use completed pairs, while each ledger retains all of its observed exits.

## Interpretation

The first 30 days are descriptive. The next 30 days are sealed until the end. Stop initiating pairs in the final 80 minutes before either boundary. Each window reports the change on a 100 USD base with ongoing position sizing. The combined view includes subsequent observations. Do not select or tune variants on validation data. No live promotion.

Use the frozen holdout once. For each of 30 comparisons, sum paired trading net differences by UTC signal date. Ignore tied days. From ten non-tied days, show two-sided exact sign tests with Bonferroni correction across all thirty. Wilson intervals for the positive-day fraction are pointwise. Serial dependence, correlated markets, missing fills and repeated inspection weaken inference. Regime splits and rolling rankings are exploratory. Keep negative outcomes.

During development the gateway checks eligibility every 15 minutes. After the first day, at most one review per seven-day slot may use the existing private question route. Require completed pairs, healthy inputs and shared spend plus reservations below 4.50 EUR. Do not retry an uncertain review. Only aggregate development results enter the question. Reviews cannot edit rules. Research costs use receipts once across the six primary accounts, split equally for comparison. Controls are separate hypothetical books. Unresolved expenses keep the total open. The 6.18 percent target is a 30-day benchmark without extrapolation.
