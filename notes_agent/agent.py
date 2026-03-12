"""
Notes Agent - Convert handwritten notes to machine-readable text using Vision API.

This module provides the production-ready Notes Agent that processes handwritten
notes from images and converts them to clean, structured markdown format.

Features:
- Vision API integration for handwriting recognition
- Image compression for token efficiency
- Markdown output formatting
- Code block and diagram extraction
"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

from agents import Agent, Runner, trace, function_tool
from config.models import Models
from config import prompts
from shared.utils import encode_image_to_base64, get_image_token_estimate


class NotesAgent:
    """Production Notes Agent for handwriting recognition and conversion"""
    
    def __init__(self):
        """Initialize Notes Agent with GPT-4o model"""
        self.model = Models.gpt_4o_mini
        self.openai_client = Models.openai_client
        
        if not self.model or not self.openai_client:
            raise RuntimeError("OpenAI API key not configured. Set OPENAI_API_KEY environment variable.")
        
        # Create the agent
        self.agent = Agent(
            name="Notes Agent",
            instructions=prompts.NOTES_AGENT_INSTRUCTIONS,
            model=self.model
        )
    
    async def process_image(
        self,
        image_path: str,
        compress: bool = True,
        max_width: int = 400,
        quality: int = 40,
        output_file: Optional[str] = None
    ) -> str:
        """
        Process a handwritten notes image and convert to markdown.
        
        Uses direct Vision API call for reliable image processing.
        
        Args:
            image_path: Path to handwritten notes image (PNG, JPEG, etc.)
            compress: Whether to compress image (default True, recommended)
            max_width: Max width for compression (default 400px)
            quality: JPEG quality for compression (default 40)
            output_file: Optional path to save markdown output
            
        Returns:
            Converted markdown string
            
        Example:
            >>> agent = NotesAgent()
            >>> result = await agent.process_image("notes.png")
            >>> print(result)
        """
        
        path = Path(image_path).expanduser().resolve()
        
        if not path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        print(f"Processing: {path.name}")
        
        # Show token estimate
        token_info = get_image_token_estimate(
            str(path),
            compressed=compress
        )
        if "estimated_tokens" in token_info:
            print(f"  Estimated tokens: ~{token_info['estimated_tokens']}")
            if "compression_ratio" in token_info:
                print(f"  Compression: {token_info['compression_ratio']:.1%}")
            print(f"  Budget: {token_info.get('safe_budget', 21000)} tokens safe limit")
            if not token_info.get("within_budget", False):
                print("  ⚠️  WARNING: Approaching rate limit!")
        
        # Encode image with compression
        print("  Encoding image...")
        image_base64, size_kb, tokens = encode_image_to_base64(
            str(path),
            compress=compress,
            max_width=max_width,
            quality=quality,
            check_rate_limit=True
        )
        
        # Call Vision API directly
        print("  Calling Vision API...")
        response = await self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=2000,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                            },
                        },
                        {
                            "type": "text",
                            "text": """Please examine this handwritten notes image and convert to clean markdown.

Extract and format:
- All handwritten text
- Any code examples with proper syntax highlighting
- Diagrams or visual elements (describe them)
- Mathematical equations if present
- Key concepts and definitions
- Structure with headings and bullet points

Return ONLY the converted markdown. Be concise and accurate."""
                        }
                    ],
                }
            ],
        )
        
        # Extract result
        result = response.choices[0].message.content
        
        print(f"  Conversion complete ({len(result)} characters)")
        
        # Save to file if requested
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(result)
            print(f"  Saved to: {output_path}")
        else:
            # Auto-save with name based on input
            auto_output = path.parent / f"{path.stem}_processed.md"
            auto_output.write_text(result)
            print(f"  Saved to: {auto_output}")
        
        return result
    
    async def process_text_description(
        self,
        description: str,
        output_file: Optional[str] = None
    ) -> str:
        """
        Process text description of handwritten notes.
        
        Useful when you have a typed version of notes that needs formatting.
        
        Args:
            description: Text description of handwritten notes
            output_file: Optional path to save markdown output
            
        Returns:
            Formatted markdown string
        """
        
        print("Processing text description...")
        result = await Runner.run(self.agent, description)
        result_str = str(result)
        
        if output_file:
            Path(output_file).write_text(result_str)
            print(f"Saved to: {output_file}")
        
        return result_str


@function_tool
def format_notes_output(
    main_content: str,
    code_blocks: str = "",
    diagrams: str = "",
    tags: str = "",
    title: str = "Processed Notes"
) -> Dict[str, str]:
    """
    Format processed notes into a clean, structured markdown document.
    
    Args:
        main_content: The main text content (handwriting converted to text)
        code_blocks: Extracted and formatted code blocks
        diagrams: Diagram descriptions and ASCII art
        tags: Tags/keywords extracted from notes
        title: Title for the notes document
        
    Returns:
        Dictionary with formatted markdown document and metadata
    """
    
    output = f"""# {title}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview

{main_content}

"""
    
    if code_blocks:
        output += f"""## Code Blocks

{code_blocks}

"""
    
    if diagrams:
        output += f"""## Diagrams & Visual Elements

{diagrams}

"""
    
    if tags:
        output += f"""## Tags & Keywords

{tags}

"""
    
    output += """---
*Generated by Notes Agent - Handwritten to Machine-Readable Conversion*
"""
    
    return {
        "status": "success",
        "formatted_notes": output,
        "sections": {
            "content": "Generated",
            "code": "Generated" if code_blocks else "None",
            "diagrams": "Generated" if diagrams else "None",
            "tags": "Generated" if tags else "None"
        }
    }


# Create module-level instance
notes_agent = NotesAgent()


async def process_notes(image_path: str) -> str:
    """
    Convenience function to process notes in one line.
    
    Example:
        >>> result = await process_notes("my_notes.png")
    """
    return await notes_agent.process_image(image_path)
