"""
AI Agents Project - Modular Agent Architecture

Complete project for:
- Converting handwritten notes to machine-readable text
- Generating Medium articles with multiple writing styles
- Sending articles via email

Modules:
- config: Centralized API client and prompt management
- shared: Shared utilities (image compression, encoding)
- notes_agent: Vision API-based handwriting recognition
- article_agent: Multi-style article generation
- email_agent: SendGrid email delivery
- workflows: Complete end-to-end pipelines

Quick Start:
    from workflows import end_to_end_pipeline
    result = await end_to_end_pipeline("image.png")
"""

from config import Models, verify_api_keys
from notes_agent import NotesAgent, process_notes
from article_agent import (
    ArticleWriters,
    article_writers,
    create_article_writer,
    article_distributor,
)
from email_agent import email_manager
from workflows import (
    image_to_article,
    article_to_email,
    end_to_end_pipeline,
)

__version__ = "1.0.0"

__all__ = [
    # Config
    "Models",
    "verify_api_keys",
    
    # Notes Agent
    "NotesAgent",
    "process_notes",
    
    # Article Agent
    "ArticleWriters",
    "article_writers",
    "create_article_writer",
    "article_distributor",
    
    # Email Agent
    "email_manager",
    
    # Workflows
    "image_to_article",
    "article_to_email",
    "end_to_end_pipeline",
]


def print_project_info():
    """Print project information and configuration status"""
    print(f"""
╔══════════════════════════════════════════════════════════════════════════╗
║          AI Agents Project - Modular Architecture v{__version__}          ║
╚══════════════════════════════════════════════════════════════════════════╝

Project Structure:
├── config/          → API clients and prompts
├── shared/          → Image compression and utilities
├── notes_agent/     → Handwriting to text conversion
├── article_agent/   → Multi-style article generation
├── email_agent/     → Email delivery via SendGrid
└── workflows/       → End-to-end pipelines

Available Workflows:
1. process_notes(image_path)       → Convert image notes to markdown
2. image_to_article(image_path)    → Image → Article
3. article_to_email(article)       → Article → Email
4. end_to_end_pipeline(image_path) → Image → Article → Email

Configuration Status:
""")
    verify_api_keys()
    print("\nFor help, see README.md or call print_project_info()")
