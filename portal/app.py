"""Self-Service Portal — Flask web UI for the Guardrails-over-Gatekeeping platform."""

from flask import Flask, render_template, jsonify

app = Flask(__name__)

STACKS = [
    {
        "id": "vpc",
        "name": "VPC",
        "description": "Shared networking layer with flow logs, public/private subnets, and NAT gateway.",
        "status": "ready",
        "icon": "🌐",
    },
    {
        "id": "ec2",
        "name": "EC2",
        "description": "Compute instance with IMDSv2, encrypted EBS, and SSM-only access.",
        "status": "ready",
        "icon": "🖥️",
    },
    {
        "id": "eks",
        "name": "Kubernetes (EKS)",
        "description": "EKS cluster with private endpoint, secrets encryption, and IRSA enabled.",
        "status": "ready",
        "icon": "☸️",
    },
]


@app.route("/")
def index():
    """Render the self-service portal dashboard."""
    return render_template("index.html", stacks=STACKS)


@app.route("/api/stacks")
def list_stacks():
    """Return available stacks as JSON."""
    return jsonify(stacks=STACKS)


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
