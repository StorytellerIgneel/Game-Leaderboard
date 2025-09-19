from clickhouse_driver import Client
from datetime import datetime, timedelta
import random
import uuid

# -------------------------------
# Connect to ClickHouse
# -------------------------------
client = Client(host='localhost', port=9000)  # default TCP port

# -------------------------------
# Create database & table
# -------------------------------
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

# -------------------------------
# Generate 500k events
# -------------------------------
players = [f"Player{i}" for i in range(1, 101)]  # 100 players
event_types = ["kill", "assist", "death"]
items = ["Sword", "Shield", "Potion", "None"]

batch_size = 5000
total_events = 500_000
events = []

for i in range(1, total_events + 1):
    event = (
        str(uuid.uuid4()),
        random.choice(players),
        random.choice(event_types),
        random.randint(10, 100),
        random.choice(items),
        datetime.now() - timedelta(days=random.randint(0, 30), seconds=random.randint(0, 86400))
    )
    events.append(event)

    if i % batch_size == 0:
        client.execute(
            "INSERT INTO gameanalytics.player_events (event_id, player_name, event_type, score, item, timestamp) VALUES",
            events
        )
        print(f"{i} events inserted...")
        events = []

# Insert any remaining events
if events:
    client.execute(
        "INSERT INTO gameanalytics.player_events (event_id, player_name, event_type, score, item, timestamp) VALUES",
        events
    )

print("500k events inserted into ClickHouse!")
