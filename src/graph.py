"""
LangGraph entry point for the chat bot.
This module exposes the graph for LangGraph to import.
"""
import sys
import os
from pathlib import Path

# Add the src directory to Python path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

# Now import the chat service
from application.services.chat_service import chat_service

# Export the graph for LangGraph
graph = chat_service.graph