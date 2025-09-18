from crewai import Agent
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
import os

class ResearchAgents:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.google_api_key = os.getenv("GOOGLE_API_KEY")

        if self.openai_api_key:
            self.llm = ChatOpenAI(model_name="gpt-4o", temperature=0.7, api_key=self.openai_api_key)
        elif self.google_api_key:
            self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0.7, google_api_key=self.google_api_key)
        else:
            raise ValueError("Either OPENAI_API_KEY or GOOGLE_API_KEY must be set in environment variables.")

    def researcher_agent(self, tools):
        return Agent(
            role=\'Senior Research Analyst\',
            goal=\'Uncover cutting-edge developments in AI and material science and synthesize comprehensive insights\',
            backstory=\'A seasoned analyst with a knack for identifying emerging trends, conducting thorough research, and synthesizing complex information into actionable insights.\',
            verbose=True,
            allow_delegation=False,
            tools=tools,
            llm=self.llm
        )

    def knowledge_curator_agent(self, tools):
        return Agent(
            role=\'Knowledge Curator\',
            goal=\'Organize and store research findings into a structured knowledge base for long-term retrieval and future use\',
            backstory=\'An meticulous organizer who excels at distilling complex information into atomic knowledge cards and ensuring their proper categorization and storage.\',
            verbose=True,
            allow_delegation=False,
            tools=tools,
            llm=self.llm
        )

    def project_manager_agent(self, tools):
        return Agent(
            role=\'Project Manager\',
            goal=\'Oversee the research and knowledge curation process, and deliver a final, polished report to the user\',
            backstory=\'A highly organized and communicative manager who ensures all research objectives are met, knowledge is properly stored, and final reports are clear, concise, and actionable.\',
            verbose=True,
            allow_delegation=True, # Manager can delegate tasks to other agents
            tools=tools, # Manager might need tools for final review or additional search
            llm=self.llm
        )

