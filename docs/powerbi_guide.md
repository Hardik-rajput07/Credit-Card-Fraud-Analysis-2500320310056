# P12: Power BI model

## A. Load the data
1. Open Power BI Desktop. Click Home > Get data > Text/CSV.
2. Choose data/clean/transactions_flagged.csv and click **Transform Data**.
3. In Power Query click Home > New source > Text/CSV and add cards_clean.csv. Do the same for merchants_clean.csv.
4. Rename the 3 queries (right-click > Rename): Transactions, Cards, Merchants.
5. In Transactions and Cards, click the type icon on card_id, choose **Text** > Replace current.
6. In Transactions set transaction_time to Date/Time and amount to Decimal number.
7. In Transactions select transaction_time, then Add Column > Date > Date Only. Rename the new column to Date.
8. Click Home > Close & Apply.

## B. Make and mark the date table
1. Click Modeling > New table and type:

       DateTable = ADDCOLUMNS(CALENDAR(DATE(2025,1,1), DATE(2025,3,31)), "Month", FORMAT([Date], "YYYY-MM"))

2. Select DateTable, click Table tools > Mark as date table, choose the Date column.

## C. Relationships (star schema)
Open Model view and drag each field onto its match. Delete any other relationship Power BI made by itself.

| From (one) | To (many) |
|---|---|
| Cards[card_id] | Transactions[card_id] |
| Merchants[merchant_id] | Transactions[merchant_id] |
| DateTable[Date] | Transactions[Date] |

Each one should be one-to-many with a single filter direction.

## D. Measures
Select Transactions, click New measure, and add these one at a time.

    Total Payments = COUNTROWS(Transactions)
Counts all payments.

    Total Amount = SUM(Transactions[amount])
Adds up all money paid.

    Fraud Payments = SUM(Transactions[is_fraud])
Counts fraud payments.

    Fraud Rate = DIVIDE([Fraud Payments], [Total Payments])
Share of payments that are fraud (format as %).

    Fraud Amount = CALCULATE([Total Amount], Transactions[is_fraud] = 1)
Money lost in fraud payments.

    Fraud Amount Share = DIVIDE([Fraud Amount], [Total Amount])
Share of money that is fraud (format as %).

    Avg Fraud Amount = CALCULATE(AVERAGE(Transactions[amount]), Transactions[is_fraud] = 1)
Average size of a fraud payment.

    Velocity Precision = DIVIDE(CALCULATE([Fraud Payments], Transactions[flag_velocity] = 1), CALCULATE([Total Payments], Transactions[flag_velocity] = 1))
Of the velocity flags, how many were fraud (format as %).

## E. Check your numbers
With no filter you should see: Total Payments 60,438; Total Amount 146,371,606.79;
Fraud Payments 667; Fraud Rate 1.10%; Fraud Amount 13,126,744.27;
Fraud Amount Share 8.97%; Avg Fraud Amount 19,680.28; Velocity Precision 91.8%.
