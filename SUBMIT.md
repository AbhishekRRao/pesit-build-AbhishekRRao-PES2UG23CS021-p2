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


## One bug I hit and how I fixed it


## What I would do with more time

- Add date-wise and rider-wise filtering.
- Add downloadable reconciliation reports.
- Introduce unique transaction IDs to distinguish duplicate payments from legitimate split payments.
- Support refunds and payment reversals.
- Add stronger input validation and more automated tests.