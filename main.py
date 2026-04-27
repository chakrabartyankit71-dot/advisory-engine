from flask import Flask, request, render_template_string
import csv
import io

app = Flask(__name__)

# ================= COMMON NODES =================

def node_relationship(txn):
    return txn["relationship"] == "related"

def node_cross_border(txn):
    return txn["residency"] == "non_resident"

def node_nature(txn):
    if txn["nature"] == "loan":
        return "Loan"
    elif txn["nature"] in ["sale", "service"]:
        return "Revenue"
    elif txn["nature"] in ["purchase", "expense"]:
        return "Expense"
    elif txn["nature"] == "investment":
        return "Investment"
    return "Other"

def node_threshold(amount, turnover):
    return amount > 0.10 * turnover


# ================= ENGINES =================

def companies_act_node(txn, turnover):
    amount = float(txn.get("amount", 0))
    flags = []

    if node_relationship(txn):
        flags.append("Sec 188")

        if node_threshold(amount, turnover):
            flags.append("Shareholder Approval")

        if node_nature(txn) == "Loan":
            flags.append("Sec 185/186")

    return flags


def income_tax_node(txn):
    flags = []

    if node_relationship(txn):
        flags.append("40A(2)")

    if node_relationship(txn) and node_cross_border(txn):
        flags.append("Transfer Pricing")

    if node_nature(txn) == "Loan":
        flags.append("Interest Risk")

    return flags


def gst_node(txn):
    flags = []

    if node_nature(txn) == "Revenue":
        flags.append("GST Supply")

    if node_nature(txn) == "Expense":
        flags.append("ITC Check")

    if node_cross_border(txn):
        flags.append("Import/Export")

    return flags


# ================= CONFLICT ENGINE =================

def detect_conflicts(ca, it, gst):

    conflicts = []

    if "Sec 188" in ca and "Transfer Pricing" in it:
        conflicts.append("Dual compliance: CA approval + TP documentation")

    if "GST Supply" in gst and "40A(2)" in it:
        conflicts.append("Pricing mismatch risk (GST vs Income Tax)")

    if "ITC Check" in gst and "Expense" in gst:
        conflicts.append("ITC eligibility vs expense treatment mismatch")

    return conflicts


# ================= MASTER =================

def evaluate(txn, turnover):

    ca = companies_act_node(txn, turnover)
    it = income_tax_node(txn)
    gst = gst_node(txn)

    conflicts = detect_conflicts(ca, it, gst)

    if "Shareholder Approval" in ca or "Transfer Pricing" in it:
        escalation = "HIGH"
    elif "Sec 188" in ca:
        escalation = "MEDIUM"
    else:
        escalation = "LOW"

    return {
        "type": node_nature(txn),
        "ca": ", ".join(ca),
        "it": ", ".join(it),
        "gst": ", ".join(gst),
        "conflicts": ", ".join(conflicts),
        "escalation": escalation
    }


# ================= UI =================

HTML = """
<h2>Integrated Advisory Engine</h2>

<form method="post" enctype="multipart/form-data">

Turnover:
<input type="number" name="turnover" required><br><br>

Upload CSV:
<input type="file" name="file">
<button type="submit">Analyze</button>

</form>

{% if rows %}

<hr>
<h3>Results</h3>

<table border="1" cellpadding="8">
<tr>
<th>#</th>
<th>Type</th>
<th>Companies Act</th>
<th>Income Tax</th>
<th>GST</th>
<th>Conflicts</th>
<th>Escalation</th>
</tr>

{% for r in rows %}
<tr>
<td>{{ loop.index }}</td>
<td>{{ r.type }}</td>
<td>{{ r.ca }}</td>
<td>{{ r.it }}</td>
<td>{{ r.gst }}</td>
<td>{{ r.conflicts }}</td>
<td><b>{{ r.escalation }}</b></td>
</tr>
{% endfor %}

</table>

{% endif %}
"""


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        turnover = float(request.form["turnover"])

        file = request.files["file"]
        stream = io.StringIO(file.stream.read().decode("UTF8"))
        reader = csv.DictReader(stream)

        rows = []

        for row in reader:

            txn = {
                "nature": row["nature"],
                "cash_flow": row["cash_flow"],
                "relationship": row["relationship"],
                "residency": row["residency"],
                "amount": row.get("amount", 0)
            }

            rows.append(evaluate(txn, turnover))

        return render_template_string(HTML, rows=rows)

    return render_template_string(HTML, rows=None)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)
