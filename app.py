from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# -----------------------------
# ADMIN CREDENTIALS
# -----------------------------
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# -----------------------------
# PARTY LIST (10 PARTIES)
# -----------------------------
parties = [
    "People’s Development Party",
    "National Welfare Front",
    "United Democratic Alliance",
    "Progressive Reform Party",
    "Green State Movement",
    "Public Unity Party",
    "New Vision Front",
    "Justice and Equality Party",
    "State Progress Alliance",
    "Citizen Power Movement"
]

# -----------------------------
# DATA STORES (IN-MEMORY)
# -----------------------------
votes = {party: 0 for party in parties}
voter_records = {}     # voter_id -> party
eye_verified = {}      # voter_id -> True

# -----------------------------
# VOTER PAGE
# -----------------------------
@app.route("/")
def index():
    return render_template("index.html", parties=parties)

# -----------------------------
# EYE BIOMETRIC (SIMULATION)
# -----------------------------
@app.route("/verify_eye", methods=["POST"])
def verify_eye():
    data = request.json
    voter_id = data.get("voter_id")
    image = data.get("image")

    if not voter_id or not image:
        return jsonify({"msg": "Eye capture failed"})

    eye_verified[voter_id] = True
    return jsonify({"msg": "Eye verified successfully"})

# -----------------------------
# VOTING + UNDO LOGIC
# -----------------------------
@app.route("/vote", methods=["POST"])
def vote():
    data = request.json
    voter_id = data.get("voter_id")
    party = data.get("party")

    if not eye_verified.get(voter_id):
        return jsonify({"msg": "Eye biometric not verified"})

    if party not in votes:
        return jsonify({"msg": "Invalid party"})

    # UNDO / REVOTE LOGIC
    if voter_id in voter_records:
        old_party = voter_records[voter_id]
        votes[old_party] -= 1

    votes[party] += 1
    voter_records[voter_id] = party

    return jsonify({"msg": f"Vote recorded for {party}"})

# -----------------------------
# ADMIN PAGE
# -----------------------------
@app.route("/admin")
def admin_page():
    return render_template("admin.html")

# -----------------------------
# ADMIN RESULTS (PROTECTED)
# -----------------------------
@app.route("/results", methods=["POST"])
def results():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if username != ADMIN_USERNAME or password != ADMIN_PASSWORD:
        return jsonify({"msg": "Unauthorized access"})

    total_votes = sum(votes.values())
    return jsonify({
        "total_votes": total_votes,
        "party_wise": votes
    })

# -----------------------------
# RUN SERVER
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)