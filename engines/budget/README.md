# Budget Engine v1 candidate
Stable ID: budget-engine. Dependency-free, integer currency amounts; browser global BudgetEngine or CommonJS. No UI, network or storage. Hosts own permissions, currency formatting, persistence and project-specific estimates.
- normalize(budget): preserves existing expense fields and legacy raffle/misc; actual, mealActual, donation, fees, advance nullable. An empty expenses array stays empty.
- copyMissing(budget, meal): fills only null actual amounts, not zero or manual amounts.
- summarize(meal, budget): forecast, recorded actual subtotal and completion count, variance, income, actual balance, optional advance settlement.
- Settlement = actual expenses − collected fees/donations − funds already advanced by sponsoring organization. Positive = additional reimbursement; negative with advance enabled = return to sponsor; without advance = activity surplus, not automatically a refund. Assumes income is available for expenses and all expenses are recorded. No per-person reimbursement ledger.
- Blank actual is unknown, explicit zero is confirmed zero. Both income types blank = pending; unused type may remain blank. Final settlement requires all actuals, income and applicable advance. Advance is not income or expense.
- Source: CLC-Darren/clc-sr-portal event budget; new logic 2026-12-11. Consumer uses immutable vendored source; no runtime dependency on GitHub. Candidate only pending browser, persistence, mobile and migration acceptance.
Tests: node --test engines/budget/budget.test.cjs. In-turn 11 calculation assertions passed; Node suite committed for later CI.
