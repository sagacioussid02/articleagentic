"""
Article Agent - Generate Medium articles with multiple writing styles.

Provides three specialized article writers:
1. Seasoned Cowboy Writer - Bold, witty, professional with storytelling
2. Imaginative Researcher - Speculative, thought-provoking, curious
3. Technical Analyst - Fact-driven, concise, professional

Support for generating articles across OpenAI, Gemini, and Claude models.
"""

from agents import Agent
from config.models import Models
from config import prompts


class ArticleWriters:
    """Collection of specialized article writing agents"""
    
    def __init__(self):
        """Initialize all three article writer agents"""
        
        # Check models are available
        if not Models.gpt_4o or not Models.gemini_flash or not Models.claude_sonnet:
            print("⚠️  Warning: Not all model providers configured")
            print("   - OpenAI (gpt-4o): " + ("✓" if Models.gpt_4o else "✗"))
            print("   - Google (Gemini): " + ("✓" if Models.gemini_flash else "✗"))
            print("   - Anthropic (Claude): " + ("✓" if Models.claude_sonnet else "✗"))
        
        # Seasoned Cowboy Writer (OpenAI GPT-4o)
        self.seasoned_writer = Agent(
            name="Seasoned Cowboy Writer",
            instructions=prompts.SEASONED_WRITER_INSTRUCTIONS,
            model=Models.gpt_4o_mini  # Using gpt-4o-mini for cost efficiency
        )
        
        # Imaginative Researcher (Gemini 2.0 Flash)
        if Models.gemini_flash:
            self.imaginative_writer = Agent(
                name="Imaginative Researcher",
                instructions=prompts.IMAGINATIVE_WRITER_INSTRUCTIONS,
                model=Models.gemini_flash
            )
        else:
            self.imaginative_writer = None
        
        # Technical Analyst (Claude 3.5 Sonnet)
        if Models.claude_sonnet:
            self.fact_writer = Agent(
                name="Technical Analyst",
                instructions=prompts.FACT_WRITER_INSTRUCTIONS,
                model=Models.claude_sonnet
            )
        else:
            self.fact_writer = None
    
    def get_tools(self):
        """
        Get article writers as tools for agent orchestration.
        
        Returns:
            List of agent tools (converted agents)
        """
        tools = []
        
        seasoned_tool = self.seasoned_writer.as_tool(
            tool_name="seasoned_writer_tool",
            tool_description="Generate a bold, engaging Medium article using seasoned cowboy writing style with wit and professional insight"
        )
        tools.append(seasoned_tool)
        
        if self.imaginative_writer:
            imaginative_tool = self.imaginative_writer.as_tool(
                tool_name="imaginative_writer_tool",
                tool_description="Create an experimental Medium article with unconventional angles, logical speculation, and thought-provoking analysis"
            )
            tools.append(imaginative_tool)
        
        if self.fact_writer:
            fact_tool = self.fact_writer.as_tool(
                tool_name="fact_writer_tool",
                tool_description="Write a professional, fact-driven Medium article that is concise, accurate, and actionable"
            )
            tools.append(fact_tool)
        
        return tools


# Module-level instance
article_writers = ArticleWriters()


def get_article_writers_tools():
    """Get article writer tools for use in other agents"""
    return article_writers.get_tools()


def create_article_writer(style: str) -> Agent:
    """
    Create a specific article writer by style.
    
    Args:
        style: One of 'seasoned', 'imaginative', 'fact'
        
    Returns:
        Agent configured for specified writing style
    """
    style = style.lower()
    
    if style == "seasoned":
        return article_writers.seasoned_writer
    elif style == "imaginative":
        return article_writers.imaginative_writer
    elif style == "fact":
        return article_writers.fact_writer
    else:
        raise ValueError(f"Unknown style: {style}. Choose from: seasoned, imaginative, fact")
