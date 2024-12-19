import pymongo
import os
from dotenv import load_dotenv

def get_connection():
    load_dotenv()
    try:
        CONNECTION_STRING = os.getenv("MONGODB_CONNECTION")
        client = pymongo.MongoClient(CONNECTION_STRING)
        client.admin.command("ping")
        return client
    except Exception as e:
        print(f"Could not connect to MongoDB: {e}")
        
if __name__ == "__main__":
    get_connection()