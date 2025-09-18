import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process

from src.agents.research_agents import ResearchAgents
from src.tools.search_tools import tavily_search_tool
from src.tools.database_tools import save_knowledge_card_tool, retrieve_knowledge_cards_tool
from src.database.turso_db import TursoDB # Import TursoDB to ensure table initialization

# Load environment variables from .env file
load_dotenv()

# --- Configuration --- #
# Ensure these environment variables are set in your .env file:
# OPENAI_API_KEY or GOOGLE_API_KEY (for LLM)
# TAVILY_API_KEY (for search tool)
# TURSO_DATABASE_URL and TURSO_AUTH_TOKEN (for Turso database)

# Initialize TursoDB to ensure the table is created
try:
    turso_db_instance = TursoDB()
    turso_db_instance.close()
except ValueError as e:
    print(f"Database configuration error: {e}. Please set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN in your .env file.")
    exit(1)
except Exception as e:
    print(f"An unexpected error occurred during database initialization: {e}")
    exit(1)

# Instantiate Agents
agents_factory = ResearchAgents()

researcher = agents_factory.researcher_agent(
    tools=[tavily_search_tool, retrieve_knowledge_cards_tool]
)

knowledge_curator = agents_factory.knowledge_curator_agent(
    tools=[save_knowledge_card_tool, retrieve_knowledge_cards_tool]
)

project_manager = agents_factory.project_manager_agent(
    tools=[retrieve_knowledge_cards_tool] # Manager might need to retrieve cards for final review
)

# --- Define Tasks --- #
research_task = Task(
    description=(
        "Conduct a comprehensive research on the latest advancements in AI applications for material science. "
        "Focus on novel methodologies, significant experimental results, and potential future implications. "
        "Identify at least 3 key breakthroughs and gather supporting evidence/sources. "
        "Use the Tavily Search Tool to find up-to-date information and the Retrieve Knowledge Cards Tool to check existing knowledge."
    ),
    expected_output=(
        "A detailed research report in markdown format, summarizing at least 3 key advancements. "
        "Each advancement should include: a clear description, its impact, supporting data/references (URLs), and potential future directions. "
        "The report should be well-structured and easy to understand."
    ),
    agent=researcher
)

curate_knowledge_task = Task(
    description=(
        "Review the research report provided by the Senior Research Analyst. "
        "Extract key findings, concepts, and data points. "
        "For each significant piece of information, create an atomic knowledge card and save it to the Turso database using the Save Knowledge Card Tool. "
        "Ensure each card has a clear title, concise content, relevant tags (e.g., \'AI\', \'Material Science\', \'Breakthrough\'), and the original source URL if available. "
        "Also, use the Retrieve Knowledge Cards Tool to avoid duplication and link new knowledge to existing ones if relevant."
    ),
    expected_output=(
        "Confirmation that all key findings from the research report have been successfully distilled into atomic knowledge cards "
        "and saved to the Turso database, along with a summary of the cards created."
    ),
    agent=knowledge_curator,
    context=[research_task] # This task depends on the output of research_task
)

final_report_task = Task(
    description=(
        "Review the research report from the Senior Research Analyst and the knowledge curation summary from the Knowledge Curator. "
        "Synthesize this information into a final, comprehensive report for the user. "
        "The report should clearly present the key findings, their implications, and confirm that the knowledge has been successfully stored in the database. "
        "Ensure the report is professional, well-structured, and easy to understand. "
        "Also, provide a brief overview of the knowledge cards created."
    ),
    expected_output=(
        "A final, polished research summary report in markdown format, ready for presentation to the user. "
        "It should include the main research findings, their implications, and a confirmation of knowledge curation."
    ),
    agent=project_manager,
    context=[research_task, curate_knowledge_task] # This task depends on both previous tasks
)

# --- Assemble the Crew --- #
project_crew = Crew(
    agents=[researcher, knowledge_curator, project_manager],
    tasks=[research_task, curate_knowledge_task, final_report_task],
    process=Process.sequential, # Tasks will be executed one after the other
    verbose=True
)

# --- Run the Crew --- #
if __name__ == "__main__":
    print("Starting AI Research Agent...")
    print("\n--- .env file configured. Running the agent ---\n")
    
    result = project_crew.kickoff()

    print("\n\n########################")
    print("## Research Agent Finished")
    print("########################\n")
    print(result)

