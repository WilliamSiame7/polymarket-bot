import os
from dotenv import load_dotenv
import psycopg2
import urllib.parse

load_dotenv()

# Manually assemble the connection string for testing
db_user = "postgres"
db_password = os.getenv("DB_PASSWORD")
db_host = "db.ytwqkzzcaqcqsingpdhv.supabase.co"
db_port = "6543"
db_name = "postgres"

print(f"Testing connection with user: {db_user}")
print(f"Password being used: {db_password}")

try:
    conn = psycopg2.connect(
        host=db_host,
        port=db_port,
        database=db_name,
        user=db_user,
        password=db_password
    )
    print("✅ SUCCESS! Database connected.")
    conn.close()
except Exception as e:
    print(f"❌ FAILED: {e}")