
import csv
from pathlib import Path
from collections import defaultdict
from decimal import Decimal

BASE_DIR = Path(__file__).resolve().parent


def read_csv(filename):
    """Read a CSV file relative to the project folder."""
    with open(
        BASE_DIR / filename,
        encoding="utf-8-sig",
        newline=""
    ) as file:
        return list(csv.DictReader(file))


def parse_amount(value):
    """Convert amounts such as '1,250' into numbers."""
    return Decimal(value.strip().replace(",", ""))


def reconcile(expected_rows=None, collection_rows=None):

    if expected_rows is None:
        expected_rows = read_csv("p2_expected_cod.csv")

    if collection_rows is None:
        collection_rows = read_csv("p2_collections.csv")

    expected_shipments = {}

    riders = defaultdict(lambda: {
        "expected": Decimal("0"),
        "collected": Decimal("0"),
        "difference": Decimal("0"),
        "mismatches": []
    })

    collections = defaultdict(list)
    issues = defaultdict(list)
    seen_records = set()

    # Step 1: Process expected shipments
    for row in expected_rows:

        shipment_id = row["shipment_id"]
        rider_id = row["rider_id"]
        amount = parse_amount(row["expected_amount"])

        expected_shipments[shipment_id] = {
            "rider_id": rider_id,
            "amount": amount
        }

        riders[rider_id]["expected"] += amount

    # Step 2: Process actual collections
    for row in collection_rows:

        shipment_id = row["shipment_id"]
        rider_id = row["rider_id"]
        amount = parse_amount(row["amount"])
        mode = row["mode"].strip().upper()
        collected_at = row["collected_at"]

        # Ensure the collecting rider exists in the report
        riders[rider_id]

        record = (
            rider_id,
            shipment_id,
            amount,
            mode,
            collected_at
        )

        # Detect exact duplicate records
        if record in seen_records:
            issues[shipment_id].append((
                rider_id,
                "Exact duplicate collection excluded"
            ))
            continue

        seen_records.add(record)

        # Detect negative amounts
        if amount < 0:
            issues[shipment_id].append((
                rider_id,
                f"Negative collection ({amount}) excluded"
            ))
            continue

        # Add valid collection
        collections[shipment_id].append({
            "rider_id": rider_id,
            "amount": amount,
            "mode": mode
        })

        riders[rider_id]["collected"] += amount

    # Step 3: Compare every shipment from both files
    all_shipments = (
        set(expected_shipments)
        | set(collections)
        | set(issues)
    )

    for shipment_id in sorted(all_shipments):

        expected = expected_shipments.get(shipment_id)
        payments = collections.get(shipment_id, [])

        shipment_issues = list(issues[shipment_id])

        total_collected = sum(
            (payment["amount"] for payment in payments),
            Decimal("0")
        )

        # Collection for an unknown shipment
        if expected is None:

            for payment in payments:
                shipment_issues.append((
                    payment["rider_id"],
                    "Unknown shipment"
                ))

        else:

            expected_rider = expected["rider_id"]
            expected_amount = expected["amount"]

            # Detect incorrect rider
            for payment in payments:

                actual_rider = payment["rider_id"]

                if actual_rider != expected_rider:

                    reason = (
                        f"Rider mismatch: assigned to "
                        f"{expected_rider}, collected by "
                        f"{actual_rider}"
                    )

                    shipment_issues.append((
                        expected_rider, reason
                    ))

                    shipment_issues.append((
                        actual_rider, reason
                    ))

            # Compare amounts collected by assigned rider
            assigned_collected = sum(
                (
                    payment["amount"]
                    for payment in payments
                    if payment["rider_id"] == expected_rider
                ),
                Decimal("0")
            )

            if expected_amount == 0:

                if total_collected > 0:
                    shipment_issues.append((
                        expected_rider,
                        "Unexpected payment for prepaid shipment"
                    ))

            elif not payments:

                shipment_issues.append((
                    expected_rider,
                    "Missing collection"
                ))

            elif assigned_collected < expected_amount:

                shortage = expected_amount - assigned_collected

                shipment_issues.append((
                    expected_rider,
                    f"Underpayment / shortage of {shortage}"
                ))

            elif assigned_collected > expected_amount:

                excess = assigned_collected - expected_amount

                shipment_issues.append((
                    expected_rider,
                    f"Overpayment of {excess}"
                ))

            # Check shipment-level excess, including wrong riders
            if (
                total_collected > expected_amount
                and total_collected != assigned_collected
            ):
                reason = (
                    f"Shipment total exceeds expected by "
                    f"{total_collected - expected_amount}"
                )

                shipment_issues.append((
                    expected_rider, reason
                ))

                for payment in payments:
                    shipment_issues.append((
                        payment["rider_id"], reason
                    ))

        # Multiple non-identical collections
        if len(payments) > 1:

            for payment in payments:
                shipment_issues.append((
                    payment["rider_id"],
                    "Multiple collections: possible duplicate"
                ))

        # Step 4: Group reasons by rider
        reasons_by_rider = defaultdict(set)

        for rider_id, reason in shipment_issues:
            reasons_by_rider[rider_id].add(reason)

        for rider_id, reasons in reasons_by_rider.items():

            rider_expected = Decimal("0")

            if expected and expected["rider_id"] == rider_id:
                rider_expected = expected["amount"]

            rider_collected = sum(
                (
                    payment["amount"]
                    for payment in payments
                    if payment["rider_id"] == rider_id
                ),
                Decimal("0")
            )

            riders[rider_id]["mismatches"].append({
                "shipment_id": shipment_id,
                "expected": rider_expected,
                "collected": rider_collected,
                "difference": rider_expected - rider_collected,
                "reason": "; ".join(sorted(reasons))
            })

    # Step 5: Calculate rider-wise differences
    for rider_id, data in riders.items():

        data["difference"] = (
            data["expected"] - data["collected"]
        )

    return dict(sorted(riders.items()))


# Run directly to test the reconciliation logic
if __name__ == "__main__":

    report = reconcile()

    for rider_id, data in report.items():

        print(f"\nRider: {rider_id}")
        print(f"Expected: {data['expected']}")
        print(f"Collected: {data['collected']}")
        print(f"Difference: {data['difference']}")

        for mismatch in data["mismatches"]:
            print(
                mismatch["shipment_id"],
                "-",
                mismatch["reason"]
            )
