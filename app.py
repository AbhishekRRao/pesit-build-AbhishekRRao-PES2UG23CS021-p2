from flask import Flask, render_template
from reconciliation import reconcile

app = Flask(__name__)


@app.route("/")
def index():

    report = reconcile()

    total_expected = sum(
        data["expected"] for data in report.values()
    )

    total_collected = sum(
        data["collected"] for data in report.values()
    )

    total_difference = total_expected - total_collected

    return render_template(
        "index.html",
        report=report,
        total_expected=total_expected,
        total_collected=total_collected,
        total_difference=total_difference
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
