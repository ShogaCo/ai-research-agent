import os
from crewai_tools import BaseTool
from tavily import TavilyClient

class TavilySearchTool(BaseTool):
    name: str = "Tavily Search Tool"
    description: str = "Useful for performing general web searches to get up-to-date information."

    def _run(self, query: str) -> str:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY environment variable not set.")
        
        tavily = TavilyClient(api_key=api_key)
        try:
            results = tavily.search(query=query, search_depth="advanced")
            # Extract relevant information from results
            # For simplicity, we'll return the content of the top result
            if results and results["results"]:
                # Concatenate content from top results for a more comprehensive answer
                combined_content = ""
                for i, res in enumerate(results["results"]):
                    if i >= 3: # Limit to top 3 results to avoid excessive output
                        break
                    combined_content += f"Source: {res["url"]}\nContent: {res["content"]}\n\n"
                return combined_content
            return "No relevant search results found."
        except Exception as e:
            return f"Error during Tavily search: {e}"

# Instantiate the tool for use in CrewAI
tavily_search_tool = TavilySearchTool()

