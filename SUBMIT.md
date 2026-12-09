## How to run

Install the dependencies using `python -m pip install -r requirements.txt`.

Run `python app.py` from the repository folder.

Open http://127.0.0.1:5000/ in a browser.

## Assumptions I made

- Both CASH and UPI are valid collection methods.
- Difference is calculated as expected amount minus collected amount.
- Shipments with zero expected amount are treated as prepaid.
- Exact duplicate collection records are counted only once.
- Multiple collections with different timestamps are counted separately but flagged for review.
- Negative collections are excluded because refund information is unavailable.
- Expected amounts belong to the assigned rider, while collected amounts belong to the rider who recorded the payment.
- Both CSV files represent the same reconciliation period.

## One thing the AI got wrong and how I caught it

The AI initially provided incorrect expected and collected totals for the dataset. I caught this by running the reconciliation script and comparing the actual output with the figures suggested by the AI. I verified the amounts against the original CSV records and confirmed that the reconciliation logic was correct, but the AI's predicted totals were inaccurate. This taught me to verify AI-generated results rather than blindly trusting them.

## One bug I hit and how I fixed it

While testing amount parsing, I encountered a decimal.InvalidOperation error because shipment SF3022 contained the amount "1,250" instead of a plain numeric value. I reproduced the issue by removing comma handling from the parsing function. I fixed it by removing commas and whitespace before converting the amount to Decimal, and verified the fix by rerunning the reconciliation program and unit tests.

## What I would do with more time

- Add date-wise and rider-wise filtering.
- Add downloadable reconciliation reports.
- Introduce unique transaction IDs to distinguish duplicate payments from legitimate split payments.
- Support refunds and payment reversals.
- Add stronger input validation and more automated tests.
