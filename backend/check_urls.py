import sqlite3

# Connect to database
conn = sqlite3.connect('digire_production.db')
cursor = conn.cursor()

# Check outlets table
cursor.execute("SELECT id, name, google_maps_url FROM outlets")
outlets = cursor.fetchall()

print("=== OUTLETS IN DATABASE ===")
for outlet in outlets:
    outlet_id, name, url = outlet
    print(f"\nID: {outlet_id}")
    print(f"Name: {name}")
    print(f"URL: {url if url else 'NULL (NOT SAVED!)'}")

conn.close()
