# P13: Power BI report (3 pages)

The mentor's prompt mentions "Returns & Discounts". This data has no returns or
discounts, so page 3 shows the fraud rules instead.

## Page 1: Overview
| Question | Visual |
|---|---|
| How big is the problem? | 4 cards: Total Payments, Fraud Payments, Fraud Rate, Fraud Amount |
| Is fraud rising? | Line chart: DateTable[Month], Fraud Rate |
| When does fraud happen? | Column chart: hour, Fraud Rate |

Slicers: Month, channel, card_type.

## Page 2: City and Category
| Question | Visual |
|---|---|
| Which city is riskiest? | Bar chart: Transactions[city], Fraud Rate |
| Which shop category is riskiest? | Bar chart: merchant_category, Fraud Rate |
| How do they combine? | Matrix: city by merchant_category, Fraud Payments |

Slicers: Month, channel.

## Page 3: Fraud Rules
| Question | Visual |
|---|---|
| How good is each rule? | Table from reports/rule_results.csv (load it as a separate table) |
| How precise is velocity? | Card: Velocity Precision |
| How many are flagged by two or more rules? | Column chart: flag_two_or_more, Total Payments |

Slicer: merchant_category.

## Drill-through (category details)
1. Add a page named "Category Details".
2. Drag merchant_category into the Drill through box of that page.
3. Add a table: transaction_id, transaction_time, amount, city, channel, is_fraud.
4. On page 2, right-click a category bar > Drill through > Category Details.

## Formatting tips
- Use one main colour (blue) and one highlight colour only for fraud.
- Keep dark text on a light background.
- Give every chart a clear title and start bar charts at zero.
- Sort bars from highest to lowest (keep hours and months in order).
- Do not rely on colour alone; turn on data labels where it helps.
