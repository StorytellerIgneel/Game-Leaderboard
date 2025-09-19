from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Connect to MySQL
def get_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',       # your MySQL user
        password='teoH0628$$$$',   # your MySQL password
        database='gameanalytics'
    )

# CREATE database & table if not exists
conn = mysql.connector.connect(host='localhost', user='root', password='teoH0628$$$$')
cursor = conn.cursor()
cursor.execute("CREATE DATABASE IF NOT EXISTS gameanalytics")
cursor.execute("""
CREATE TABLE IF NOT EXISTS gameanalytics.player_events (
    event_id VARCHAR(36) PRIMARY KEY,
    player_name VARCHAR(50),
    event_type VARCHAR(20),
    score INT,
    item VARCHAR(50),
    timestamp DATETIME
)
""")
conn.commit()
cursor.close()
conn.close()

# CREATE: Add new click event
@app.route("/events", methods=["POST"])
def add_event():
    data = request.json
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO player_events (event_id, player_name, event_type, score, item, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (str(uuid.uuid4()), data["player_name"], data["event_type"], data.get("score",0), data.get("item",""), datetime.now()))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Event added"}), 201

# READ: Player events
@app.route("/events/<player_name>", methods=["GET"])
def get_events(player_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT player_name, event_type, score, item, timestamp
        FROM player_events
        WHERE player_name=%s
        ORDER BY timestamp DESC
    """, (player_name,))
    rows = cursor.fetchall()
    events = [{"player_name": r[0], "event_type": r[1], "score": r[2], "item": r[3], "timestamp": str(r[4])} for r in rows]
    cursor.close()
    conn.close()
    return jsonify(events)

# READ: Leaderboard
@app.route("/leaderboard", methods=["GET"])
def leaderboard():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT player_name, SUM(score) AS total_score
        FROM player_events
        WHERE event_type='kill'
        GROUP BY player_name
        ORDER BY total_score DESC
        LIMIT 10
    """)
    rows = cursor.fetchall()
    leaderboard = [{"player_name": r[0], "total_score": r[1]} for r in rows]
    cursor.close()
    conn.close()
    return jsonify(leaderboard)

# DELETE: Reset player events
@app.route("/reset_event/<player_name>", methods=["DELETE"])
def delete_events(player_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM player_events WHERE player_name=%s", (player_name,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": f"All events for {player_name} deleted"}), 200

if __name__ == "__main__":
    app.run(debug=True)
