from typing import Any
import logging
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from domain.agent_state import AgentState
from config.prompt_loader import prompt_loader

logger = logging.getLogger(__name__)

class CatalogAgent:    
    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.system_prompt_template = prompt_loader.load("catalog_agent_system")
    
    def execute(self, state: AgentState) -> dict[str, Any]:
        query = state["query"]
        
        try:            
            result = self.llm.invoke([
                SystemMessage(content=self.system_prompt_template.format()),
                HumanMessage(content=query)
            ])
            
            response = result.content if isinstance(result.content, str) else str(result.content)
            
            return {
                "response": response,
            }
            
        except Exception as e:
            logger.error(f"Error en catalog_agent: {e}")
            return {
                "response": "Disculpa, tuve un problema al buscar en el catálogo.",
            }
