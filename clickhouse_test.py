import time
from clickhouse_driver import Client

client = Client(host='localhost', port=9000)

# Measure leaderboard query time
start = time.time()
rows = client.execute("""
    SELECT player_name, SUM(score) AS total_score
    FROM gameanalytics.player_events
    WHERE event_type='kill'
    GROUP BY player_name
    ORDER BY total_score DESC
    LIMIT 10
""")
end = time.time()

print(f"ClickHouse leaderboard query took: {end - start:.4f} seconds")
print("Top 10 players:", rows)
