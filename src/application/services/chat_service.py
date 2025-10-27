from typing import Any
import logging

from config.settings import env

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.state import CompiledStateGraph
from pydantic import SecretStr

from domain.agent_state import AgentState

from application.agents import (
    OrchestratorAgent,
    GeneralAgent,
    CatalogAgent,
)

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self):        
        api_key = env.openai_api_key
        if not api_key:
            raise ValueError("OPENAI_API_KEY no configurada en el entorno.")
        
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.2,
            api_key=SecretStr(api_key)
        )
        
        self.orchestrator_agent = OrchestratorAgent(self.llm)
        self.general_agent = GeneralAgent(self.llm)
        self.catalog_agent = CatalogAgent(self.llm)
        
        self.graph = self._build_graph()

    def _build_graph(self) -> CompiledStateGraph:        
        graph_builder = StateGraph(AgentState)
        
        def format_output(state: AgentState) -> dict[str, Any]:
            response = state.get("response", "")
            
            return {"final_message": response}
        
        def route_by_intent(state: AgentState) -> str:
            intent = state.get("intent", "GENERAL")
            
            routing = {
                "GENERAL": "general_agent",
                "CATALOG_SEARCH": "catalog_agent",
            }
            
            next_node = routing.get(intent, "general_agent")
            return next_node
        
        graph_builder.add_node("orchestrator_agent", self.orchestrator_agent.execute)
        graph_builder.add_node("general_agent", self.general_agent.execute)
        graph_builder.add_node("catalog_agent", self.catalog_agent.execute)
        graph_builder.add_node("format_output", format_output)
        
        graph_builder.add_edge(START, "orchestrator_agent")
        
        graph_builder.add_conditional_edges(
            "orchestrator_agent",
            route_by_intent,
            {
                "general_agent": "general_agent",
                "catalog_agent": "catalog_agent",
            }
        )
        
        graph_builder.add_edge("general_agent", "format_output")
        graph_builder.add_edge("catalog_agent", "format_output")
        graph_builder.add_edge("format_output", END)
        
        compiled_graph = graph_builder.compile()
        
        return compiled_graph

    def process_message(
        self, user_input: str
    ) -> str:
        try:
            initial_state = {
                "query": user_input,
                "intent": "",
                "response": "",
                "final_message": "",
            }
            
            result = self.graph.invoke(initial_state)
            
            final_message = result.get("final_message", "")
            
            return final_message
        
        except Exception as e:
            logger.exception(f"Error ejecutando el grafo LangGraph: {e}")
            return "Lo siento, tuve un problema procesando tu solicitud. "        
    
chat_service = ChatService()