"""
Article Distributor - Orchestrates article generation and email delivery.

Coordinates the workflow:
1. Generate article using appropriate writing style
2. Hand off to Email Manager for formatting and sending
"""

from agents import Agent
from config.models import Models
from config import prompts
from .writers import get_article_writers_tools


def create_article_distributor():
    """
    Create the Article Distribution Manager agent.
    
    This agent coordinates:
    - Article generation using specialized writers
    - Handoff to Email Manager for delivery
    
    Returns:
        Agent configured as Article Distribution Manager
    """
    
    # Get article writing tools
    article_tools = get_article_writers_tools()
    
    # Create the distributor agent
    distributor = Agent(
        name="Article Distribution Manager",
        instructions=prompts.ARTICLE_DISTRIBUTOR_INSTRUCTIONS,
        tools=article_tools,
        model=Models.gpt_4o_mini
    )
    
    return distributor


# Module-level instance
article_distributor = create_article_distributor()
