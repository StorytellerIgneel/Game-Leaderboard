import time
import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="teoH0628$$$$",
    database="gameanalytics"
)
cur = conn.cursor()

# Measure leaderboard query time
start = time.time()
cur.execute("""
    SELECT player_name, SUM(score) AS total_score
    FROM player_events
    WHERE event_type='kill'
    GROUP BY player_name
    ORDER BY total_score DESC
    LIMIT 10
""")
rows = cur.fetchall()
end = time.time()

print(f"MySQL leaderboard query took: {end - start:.4f} seconds")
print("Top 10 players:", rows)

cur.close()
conn.close()
