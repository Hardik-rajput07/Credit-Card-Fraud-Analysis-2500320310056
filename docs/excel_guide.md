# P14: Excel route

Start from the 3 files in data/raw (run src/generate_data.py if they are missing).

## 1. Load
For each file: Data > Get Data > From Text/CSV > Transform Data.
In Applied Steps delete "Changed Type", so Excel does not change values by itself.
Set card_id to **Text** (Excel loses digits of 16-digit numbers).

## 2. Clean cards
1. Select all columns > Home > Remove Rows > Remove Duplicates.
2. card_type: Transform > Format > Trim, then Capitalize Each Word. Replace "Rupay" with "RuPay".
3. home_city: Replace Values, empty with "Unknown".
4. credit_limit: set to Whole Number. Replace negative values with null using Add Column > Conditional Column,
   then fill null with the median (Transform > Statistics > Median shows it).

## 3. Clean merchants
Remove duplicates. merchant_category: Trim, then lowercase. city: replace empty with "Unknown".

## 4. Clean transactions (in this order)
1. Select all columns > Remove Duplicates.
2. Add Column > Custom Column, name it time:

       try DateTime.FromText([transaction_time], [Format="yyyy-MM-dd HH:mm:ss", Culture="en-US"])
       otherwise DateTime.FromText([transaction_time], [Format="dd-MM-yyyy HH:mm", Culture="en-US"])

   Set it to Date/Time. This also "replaces errors" from the second date format.
3. city: Trim, Capitalize Each Word, replace empty with "Unknown".
4. channel: Trim, Capitalize Each Word, replace "Pos" with "POS", empty with "Unknown".
5. amount: set to Decimal Number. Filter out null, then keep only values greater than 0.
6. is_fraud: set to Whole Number.
7. Home > Merge Queries with cards on card_id, Join kind **Inner**.
8. Merge with merchants on merchant_id (Left Outer) and expand merchant_category.
9. Add Column from time: Time > Hour, and a Month column with Date.ToText([time], "yyyy-MM").
10. Close & Load To > Table. Name the table transactions.

Note: removed rows are not saved here. The Python script keeps them in rejected_rows.csv.

## 5. Pivot tables
Insert > PivotTable from the transactions table. For each question put the field in Rows,
and add is_fraud twice in Values: once as Sum (fraud count), once as Average (format as %, fraud rate).

| Question | Rows field |
|---|---|
| Which category is riskiest? | merchant_category |
| Which city is riskiest? | city |
| Online or POS? | channel |
| Monthly trend? | Month |
| Which hour is riskiest? | Hour |

## 6. Dashboard sheet
1. Make a sheet named Dashboard.
2. For each pivot: PivotTable Analyze > PivotChart, then move the chart to Dashboard.
3. Select one pivot > Insert Slicer > channel, Month, merchant_category.
4. Right-click each slicer > Report Connections > tick all pivot tables.

## 7. Cross-check totals
| Formula | Expected |
|---|---|
| =ROWS(transactions[transaction_id]) | 60438 |
| =SUM(transactions[amount]) | 146371606.79 |
| =SUM(transactions[is_fraud]) | 667 |
| =AVERAGE(transactions[is_fraud]) | 1.10% |
| =SUMIFS(transactions[amount], transactions[is_fraud], 1) | 13126744.27 |
| =COUNTIFS(transactions[merchant_category], "electronics", transactions[is_fraud], 1) | 164 |

These formulas ignore slicers, so use them to check the unfiltered totals.
