"""
Centralized model and client configuration for all agents.
Supports OpenAI, Gemini, and Claude models across the application.
"""

import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import OpenAIChatCompletionsModel

# Load environment variables
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY')

# API Endpoints
OPENAI_BASE_URL = "https://api.openai.com/v1"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
ANTHROPIC_BASE_URL = "https://api.anthropic.com/v1"


class Models:
    """Centralized model management"""
    
    # OpenAI client
    openai_client = AsyncOpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
    
    # Gemini client (compatible with OpenAI SDK)
    gemini_client = AsyncOpenAI(
        base_url=GEMINI_BASE_URL,
        api_key=GOOGLE_API_KEY
    ) if GOOGLE_API_KEY else None
    
    # Claude client (compatible with OpenAI SDK)
    claude_client = AsyncOpenAI(
        base_url=ANTHROPIC_BASE_URL,
        api_key=ANTHROPIC_API_KEY
    ) if ANTHROPIC_API_KEY else None
    
    # Model instances for agents
    gpt_4o_mini = OpenAIChatCompletionsModel(
        model="gpt-4o-mini",
        openai_client=openai_client
    ) if OPENAI_API_KEY else None
    
    gpt_4o = OpenAIChatCompletionsModel(
        model="gpt-4o",
        openai_client=openai_client
    ) if OPENAI_API_KEY else None
    
    gemini_flash = OpenAIChatCompletionsModel(
        model="gemini-2.0-flash",
        openai_client=gemini_client
    ) if GOOGLE_API_KEY else None
    
    claude_sonnet = OpenAIChatCompletionsModel(
        model="claude-3-5-sonnet",
        openai_client=claude_client
    ) if ANTHROPIC_API_KEY else None


def verify_api_keys():
    """Verify that required API keys are configured"""
    keys = {
        "OPENAI_API_KEY": OPENAI_API_KEY,
        "GOOGLE_API_KEY": GOOGLE_API_KEY,
        "ANTHROPIC_API_KEY": ANTHROPIC_API_KEY,
        "SENDGRID_API_KEY": SENDGRID_API_KEY,
    }
    
    print("API Configuration Status:")
    print("-" * 50)
    for key_name, key_value in keys.items():
        status = "✓ Set" if key_value else "✗ Not Set"
        print(f"{key_name}: {status}")
    print("-" * 50)
    
    if not OPENAI_API_KEY:
        print("⚠️  WARNING: OPENAI_API_KEY not configured")
        print("   Notes and Article agents will not work")
    
    if not SENDGRID_API_KEY:
        print("⚠️  WARNING: SENDGRID_API_KEY not configured")
        print("   Email sending will not work")


if __name__ == "__main__":
    verify_api_keys()
