from flask import Flask, request, jsonify
from flask_cors import CORS
from clickhouse_driver import Client
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)
client = Client(host='localhost', port=9000)  # default ClickHouse TCP port

# CREATE database & table
client.execute("CREATE DATABASE IF NOT EXISTS gameanalytics")
client.execute("""
CREATE TABLE IF NOT EXISTS gameanalytics.player_events
(
    event_id String,
    player_name String,
    event_type String,
    score UInt32,
    item String,
    timestamp DateTime
)
ENGINE = MergeTree()
ORDER BY (timestamp, player_name)
""")

# to avoid PartiallyConsumedQueryError
def get_client():
    return Client(host='localhost', port=9000)


# CREATE: Add new click event
@app.route("/events", methods=["POST"])
def add_event():
    data = request.json
    client.execute(
        "INSERT INTO gameanalytics.player_events (event_id, player_name, event_type, score, item, timestamp) VALUES",
        [(str(uuid.uuid4()), data["player_name"], data["event_type"], data.get("score", 0), data.get("item",""), datetime.now())]
    )
    return jsonify({"message": "Event added"}), 201

# READ: Player events
@app.route("/events/<player_name>", methods=["GET"])
def get_events(player_name):
    client = get_client()
    rows = client.execute(f"""
        SELECT * FROM gameanalytics.player_events 
        WHERE player_name='{player_name}' 
        ORDER BY timestamp DESC
    """)
    events = [
        {"player_name": r[1], "event_type": r[2], "score": r[3], "item": r[4], "timestamp": str(r[5])}
        for r in rows
    ]
    return jsonify(events)

# READ: Leaderboard
@app.route("/leaderboard", methods=["GET"])
def leaderboard():
    client = get_client()
    rows = client.execute("""
        SELECT player_name, SUM(score) AS total_score
        FROM gameanalytics.player_events
        WHERE event_type='kill'
        GROUP BY player_name
        ORDER BY total_score DESC
        LIMIT 10
    """)
    return jsonify([{"player_name": r[0], "total_score": r[1]} for r in rows])

@app.route("/change_name", methods=["PUT"])
def change_name():
    """
    JSON payload: {"old_name": "Player53", "new_name": "Player531"}
    """
    data = request.json
    old_name = data.get("old_name")
    new_name = data.get("new_name")
    if not old_name or not new_name:
        return jsonify({"error": "Both old_name and new_name required"}), 400

    client = get_client()

    # Step 1: Insert new rows with the new player name
    client.execute(f"""
        INSERT INTO gameanalytics.player_events
        SELECT event_id, '{new_name}', event_type, score, item, timestamp
        FROM gameanalytics.player_events
        WHERE player_name = '{old_name}'
    """)

    # Step 2: Delete old rows
    client.execute(f"""
        ALTER TABLE gameanalytics.player_events
        DELETE WHERE player_name = '{old_name}'
    """)

    return jsonify({"message": f"Updated player name from {old_name} to {new_name}"}), 200

# DELETE: Reset player events
@app.route("/reset_event/<player_name>", methods=["DELETE"])
def delete_events(player_name):
    client = get_client()
    client.execute(f"ALTER TABLE gameanalytics.player_events DELETE WHERE player_name='{player_name}'")
    return jsonify({"message": f"All events for {player_name} deleted"}), 200

if __name__ == "__main__":
    app.run(debug=True)
