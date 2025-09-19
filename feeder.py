import mysql.connector
from datetime import datetime, timedelta
import random
import uuid

# -------------------------------
# Connect to MySQL
# -------------------------------
conn = mysql.connector.connect(
        host='localhost',
        user='root',       # your MySQL user
        password='teoH0628$$$$',   # your MySQL password
        database='gameanalytics'
    )
cursor = conn.cursor()

# -------------------------------
# Create table
# -------------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS player_events (
    event_id VARCHAR(36) PRIMARY KEY,
    player_name VARCHAR(50),
    event_type VARCHAR(20),
    score INT,
    item VARCHAR(50),
    timestamp DATETIME
)
""")

# -------------------------------
# Generate 500k events
# -------------------------------
players = [f"Player{i}" for i in range(1, 101)]  # 100 players
event_types = ["kill", "assist", "death"]
items = ["Sword", "Shield", "Potion", "None"]

batch_size = 5000
total_events = 500_000
events = []

for i in range(total_events):
    event = (
        str(uuid.uuid4()),
        random.choice(players),
        random.choice(event_types),
        random.randint(10, 100),  # score
        random.choice(items),
        datetime.now() - timedelta(days=random.randint(0, 30), seconds=random.randint(0, 86400))
    )
    events.append(event)

    if len(events) == batch_size:
        cursor.executemany("""
            INSERT INTO player_events (event_id, player_name, event_type, score, item, timestamp)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, events)
        conn.commit()
        print(f"{i+1} events inserted...")
        events = []

# Insert remaining events
if events:
    cursor.executemany("""
        INSERT INTO player_events (event_id, player_name, event_type, score, item, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, events)
    conn.commit()

print("500k events inserted!")

cursor.close()
conn.close()
