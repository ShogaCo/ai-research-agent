import os
from libsql_client import Client, Config

class TursoDB:
    def __init__(self):
        self.url = os.getenv("TURSO_DATABASE_URL")
        self.auth_token = os.getenv("TURSO_AUTH_TOKEN")
        if not self.url or not self.auth_token:
            raise ValueError("TURSO_DATABASE_URL and TURSO_AUTH_TOKEN must be set in environment variables.")
        self.client = Client(Config(url=self.url, auth_token=self.auth_token))
        self._initialize_db()

    def _initialize_db(self):
        # Create a table to store research findings if it doesn't exist
        # This table will store atomic knowledge cards as discussed
        self.client.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT,
                source_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("Turso database initialized and 'knowledge_cards' table ensured.")

    def save_knowledge_card(self, title: str, content: str, tags: str = None, source_url: str = None):
        try:
            self.client.execute(
                "INSERT INTO knowledge_cards (title, content, tags, source_url) VALUES (?, ?, ?, ?)",
                [title, content, tags, source_url]
            )
            print(f"Knowledge card '{title}' saved successfully.")
            return {"status": "success", "message": f"Knowledge card '{title}' saved.", "title": title}
        except Exception as e:
            print(f"Error saving knowledge card: {e}")
            return {"status": "error", "message": str(e)}

    def retrieve_knowledge_cards(self, query: str = None, tags: str = None, limit: int = 10):
        try:
            sql_query = "SELECT id, title, content, tags, source_url, created_at FROM knowledge_cards"
            params = []
            conditions = []

            if query:
                conditions.append("(title LIKE ? OR content LIKE ?)")
                params.extend([f"%{query}%", f"%{query}%"])
            if tags:
                conditions.append("tags LIKE ?")
                params.append(f"%{tags}%")

            if conditions:
                sql_query += " WHERE " + " AND ".join(conditions)

            sql_query += f" ORDER BY created_at DESC LIMIT {limit}"

            rows = self.client.execute(sql_query, params).rows
            results = []
            for row in rows:
                results.append({
                    "id": row[0],
                    "title": row[1],
                    "content": row[2],
                    "tags": row[3],
                    "source_url": row[4],
                    "created_at": row[5]
                })
            print(f"Retrieved {len(results)} knowledge cards.")
            return results
        except Exception as e:
            print(f"Error retrieving knowledge cards: {e}")
            return {"status": "error", "message": str(e)}

    def close(self):
        self.client.close()
        print("Turso database connection closed.")

# Example Usage (for testing purposes)
if __name__ == "__main__":
    # For local testing, you might need to set these env vars directly or via a .env file
    # os.environ["TURSO_DATABASE_URL"] = "your_turso_url"
    # os.environ["TURSO_AUTH_TOKEN"] = "your_turso_auth_token"

    try:
        db = TursoDB()
        # Test saving a card
        db.save_knowledge_card(
            title="AI in Material Science Overview",
            content="AI is revolutionizing material science by accelerating discovery, optimizing synthesis, and predicting properties.",
            tags="AI, Material Science, Overview",
            source_url="https://example.com/ai-materials-overview"
        )

        # Test retrieving cards
        cards = db.retrieve_knowledge_cards(query="AI", tags="Material Science")
        for card in cards:
            print(card)

    except ValueError as ve:
        print(f"Configuration Error: {ve}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        if 'db' in locals() and db.client.is_open():
            db.close()

