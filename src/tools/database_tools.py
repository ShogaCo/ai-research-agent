from crewai_tools import BaseTool
from src.database.turso_db import TursoDB

class SaveKnowledgeCardTool(BaseTool):
    name: str = "Save Knowledge Card Tool"
    description: str = "Useful for saving a new knowledge card to the Turso database. Input should be a JSON string with 'title', 'content', 'tags' (optional), and 'source_url' (optional) fields."

    def _run(self, json_input: str) -> str:
        try:
            import json
            data = json.loads(json_input)
            db = TursoDB()
            result = db.save_knowledge_card(
                title=data.get("title"),
                content=data.get("content"),
                tags=data.get("tags"),
                source_url=data.get("source_url")
            )
            db.close()
            return json.dumps(result)
        except Exception as e:
            return f"Error saving knowledge card: {e}"

class RetrieveKnowledgeCardsTool(BaseTool):
    name: str = "Retrieve Knowledge Cards Tool"
    description: str = "Useful for retrieving knowledge cards from the Turso database based on a query or tags. Input should be a JSON string with 'query' (optional), 'tags' (optional), and 'limit' (optional, default 10) fields."

    def _run(self, json_input: str) -> str:
        try:
            import json
            data = json.loads(json_input)
            db = TursoDB()
            results = db.retrieve_knowledge_cards(
                query=data.get("query"),
                tags=data.get("tags"),
                limit=data.get("limit", 10)
            )
            db.close()
            return json.dumps(results)
        except Exception as e:
            return f"Error retrieving knowledge cards: {e}"

# Instantiate the tools for use in CrewAI
save_knowledge_card_tool = SaveKnowledgeCardTool()
retrieve_knowledge_cards_tool = RetrieveKnowledgeCardsTool()

