"""
Example Usage - Complete Workflows

Shows how to use all agents and workflows in practical scenarios.
"""

import asyncio
import os
from pathlib import Path

# Import all agents and workflows
from notes_agent import process_notes, NotesAgent
from article_agent import (
    create_article_writer,
    article_writers,
)
from email_agent import email_manager
from workflows import (
    image_to_article,
    article_to_email,
    end_to_end_pipeline,
)
from config import verify_api_keys


async def example_1_process_image_notes():
    """Example 1: Convert handwritten notes to markdown"""
    
    print("\n" + "=" * 70)
    print("EXAMPLE 1: Process Image Notes")
    print("=" * 70)
    
    # Check if sample image exists
    image_path = "./images/ShorsAlgorithm.png"
    
    if not Path(image_path).exists():
        print(f"Demo: Would process {image_path}")
        print("(Image not found, skipping actual processing)")
        return
    
    print(f"Processing: {image_path}")
    
    try:
        # Process the image
        result = await process_notes(image_path)
        
        print(f"\n✓ Conversion complete ({len(result)} characters)")
        print("\nSample output (first 500 chars):")
        print("-" * 70)
        print(result[:500] + "...")
        
    except Exception as e:
        print(f"✗ Error: {e}")


async def example_2_generate_article_style():
    """Example 2: Generate article in specific style"""
    
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Generate Article with Different Styles")
    print("=" * 70)
    
    # Sample content
    topic = "Quantum Machine Learning and Shor's Algorithm"
    
    # Get different writers
    styles = {
        "seasoned": "bold, witty, professional",
        "imaginative": "speculative, thought-provoking",
        "fact": "fact-driven, concise"
    }
    
    for style, description in styles.items():
        print(f"\n[{style.upper()}] {description}")
        print("-" * 70)
        
        writer = create_article_writer(style)
        
        prompt = f"Write a brief (3-5 sentences) Medium article intro about {topic} in your style."
        
        print(f"Model: {writer.model}")
        print(f"(Example only - full generation would take longer)")


async def example_3_end_to_end_workflow():
    """Example 3: Complete Image → Article → Email pipeline"""
    
    print("\n" + "=" * 70)
    print("EXAMPLE 3: End-to-End Pipeline")
    print("=" * 70)
    
    print("\nWorkflow: Handwritten Notes → Medium Article → Email")
    print("=" * 70)
    
    image_path = "./images/ShorsAlgorithm.png"
    
    if not Path(image_path).exists():
        print(f"Demo: Would run complete pipeline on {image_path}")
        print("Steps:")
        print("  1. Extract handwritten notes from image")
        print("  2. Generate Medium article from notes")
        print("  3. Format and send via email")
        print("\n(Image not found, skipping actual execution)")
        return
    
    print(f"Image: {image_path}")
    print("\nStarting pipeline...")
    
    try:
        # Run end-to-end
        result = await end_to_end_pipeline(image_path, article_style="seasoned")
        
        print(f"\n✓ Pipeline Status: {result.get('status', 'unknown')}")
        
        if 'article' in result:
            print(f"  Article generated: {len(result['article'])} characters")
        
        if 'email' in result:
            print(f"  Email status: {result['email'].get('status', 'unknown')}")
        
    except Exception as e:
        print(f"✗ Pipeline error: {e}")


async def example_4_manual_workflow():
    """Example 4: Build custom workflow manually"""
    
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Manual Workflow Control")
    print("=" * 70)
    
    print("\nManual steps with error handling:")
    print("=" * 70)
    
    # Step 1: Process notes
    print("\n[STEP 1] Processing notes...")
    notes_content = "Sample handwritten transcript:\n\nQuantum: Superposition + Entanglement\nShor's: Integer Factorization\n"
    print(f"  Notes: {len(notes_content)} characters")
    
    # Step 2: Generate article
    print("\n[STEP 2] Generating article...")
    article_content = "# Quantum Machine Learning\nA deep dive into quantum algorithms..."
    print(f"  Article: {len(article_content)} characters")
    
    # Step 3: Format email
    print("\n[STEP 3] Formatting and sending email...")
    email_request = f"Send this article: {article_content[:100]}..."
    print("  Email: Prepared (not actually sent in demo)")
    
    print("\n✓ Manual workflow complete")


async def example_5_configuration_check():
    """Example 5: Check configuration and setup"""
    
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Configuration Status")
    print("=" * 70)
    
    verify_api_keys()
    
    print("\nFolder Structure:")
    print("-" * 70)
    
    folders = [
        "config",
        "shared",
        "notes_agent",
        "article_agent",
        "email_agent",
        "workflows",
    ]
    
    for folder in folders:
        path = Path(folder)
        status = "✓" if path.exists() else "✗"
        print(f"{status} {folder}/")


async def main():
    """Run all examples"""
    
    print("\n╔════════════════════════════════════════════════════════════════════════════╗")
    print("║                        AI Agents - Usage Examples                         ║")
    print("╚════════════════════════════════════════════════════════════════════════════╝")
    
    # Show examples
    await example_5_configuration_check()
    await example_1_process_image_notes()
    await example_2_generate_article_style()
    await example_3_end_to_end_workflow()
    await example_4_manual_workflow()
    
    print("\n" + "=" * 70)
    print("All examples complete!")
    print("=" * 70)
    print("\nNext Steps:")
    print("1. Update .env with your API keys")
    print("2. Try: result = await process_notes('your_image.png')")
    print("3. Try: result = await end_to_end_pipeline('your_image.png')")
    print("4. Check README.md for more information")


if __name__ == "__main__":
    asyncio.run(main())
