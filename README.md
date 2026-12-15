# Elamathy

**AI engineering · Data analytics · Software development**

I build tools for exploring data and checking how well predictions hold up. I’m looking for an entry-level role where I can work on models, analysis or the software people use to make decisions.

## [IntelliOps](https://github.com/Elamathyy/Elamathyy/tree/main/projects/intelliops) · Forecasting demand a week ahead

Can a planner beat last week’s rental counts without knowing next week’s weather?

Across **52 weeks** of Washington, DC bike rentals, Ridge regression reduced mean absolute error by **17.9%** compared with repeating the previous week. It won 36 weeks. The dashboard opens the study at the largest miss so you can see exactly where the model struggled.

[Download the offline dashboard](https://github.com/Elamathyy/Elamathyy/raw/refs/heads/main/projects/intelliops/index.html) · [Read the study](https://github.com/Elamathyy/Elamathyy/tree/main/projects/intelliops#bike-demand-study) · [Inspect the model](https://github.com/Elamathyy/Elamathyy/blob/main/projects/intelliops/benchmark.py)

Open the downloaded HTML file and choose **Bike demand**. The other tabs use synthetic retail data or a CSV you supply.

[![IntelliOps weekly comparison, with the worst daily error and its underlying predictions](https://github.com/Elamathyy/Elamathyy/raw/refs/heads/main/projects/intelliops/demand.png)](https://github.com/Elamathyy/Elamathyy/tree/main/projects/intelliops)

### Explore the implementation

| Area | What to look for |
| --- | --- |
| Machine learning | [How the tests check for future data leakage](https://github.com/Elamathyy/Elamathyy/blob/main/projects/intelliops/test_benchmark.py) |
| Data analysis | [SQL aggregation and revenue comparisons](https://github.com/Elamathyy/Elamathyy/blob/main/projects/intelliops/app.py) |
| Software engineering | [Browser tests for CSV import, exports and mobile layouts](https://github.com/Elamathyy/Elamathyy/blob/main/projects/intelliops/browser-test.cjs) |

## More projects

- [MoneyVault](https://github.com/Elamathyy/AT-App) — A React app with English and Tamil interfaces, local storage and QR code generation.
- [Nexora-GDE](https://github.com/Elamathyy/Nexora-GDE-WEBSITE) — A web assistant project using React, TypeScript and the Gemini API.

[Browse all public repositories](https://github.com/Elamathyy?tab=repositories)
