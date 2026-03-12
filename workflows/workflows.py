"""
Complete workflows combining Notes, Article, and Email agents.

Available workflows:
1. Image to Article - Convert image notes → generate article
2. Article to Email - Generate article → send via email
3. End-to-End - Image → Article → Email delivery
"""

from agents import Runner, trace
from article_agent import article_distributor
from email_agent import email_manager
from notes_agent import process_notes


async def image_to_article(
    image_path: str,
    article_style: str = "seasoned"
) -> str:
    """
    Convert handwritten notes image to a Medium article.
    
    Pipeline:
    1. Process image with Notes Agent
    2. Pass result to Article Distributor
    
    Args:
        image_path: Path to handwritten notes image
        article_style: Writing style (seasoned, imaginative, fact)
        
    Returns:
        Generated article as string
        
    Example:
        >>> article = await image_to_article("notes.png", style="imaginative")
    """
    print("=" * 70)
    print("WORKFLOW: Image to Article")
    print("=" * 70)
    
    # Step 1: Convert image notes
    print("\n[1/2] Converting handwritten notes...")
    notes_content = await process_notes(image_path)
    
    if not notes_content:
        raise ValueError("Failed to extract notes from image")
    
    print(f"      Extracted {len(notes_content)} characters")
    
    # Step 2: Generate article
    print(f"\n[2/2] Generating {article_style} article...")
    article_request = f"""
    Generate a {article_style} style Medium article based on these notes:
    
    {notes_content}
    
    Make it engaging and well-structured for Medium readers.
    """
    
    with trace("Image to Article Workflow"):
        result = await Runner.run(article_distributor, article_request)
    
    return str(result)


async def article_to_email(article_content: str) -> dict:
    """
    Format and send an article via email.
    
    Pipeline:
    1. Article handed to Email Manager
    2. Subject line generated
    3. HTML conversion
    4. Send via SendGrid
    
    Args:
        article_content: Article text/markdown to send
        
    Returns:
        Dict with status and delivery info
        
    Example:
        >>> result = await article_to_email(article_text)
        >>> print(result['status'])
    """
    print("=" * 70)
    print("WORKFLOW: Article to Email")
    print("=" * 70)
    
    email_request = f"""
    I have an article that needs to be formatted and sent via email.
    
    Article content:
    {article_content}
    
    Please:
    1. Generate a compelling subject line
    2. Convert to professional HTML email
    3. Send the email
    """
    
    print("[1/1] Sending article via email...")
    with trace("Article to Email Workflow"):
        result = await Runner.run(email_manager, email_request)
    
    return {
        "status": "completed",
        "message": str(result)
    }


async def end_to_end_pipeline(
    image_path: str,
    article_style: str = "seasoned"
) -> dict:
    """
    Complete pipeline: Image → Article → Email.
    
    Converts handwritten notes to article and sends via email in one workflow.
    
    Args:
        image_path: Path to handwritten notes image
        article_style: Writing style (seasoned, imaginative, fact)
        
    Returns:
        Dict with pipeline results and status
        
    Example:
        >>> result = await end_to_end_pipeline("notes.png")
    """
    print("=" * 70)
    print("WORKFLOW: End-to-End (Image → Article → Email)")
    print("=" * 70)
    
    results = {}
    
    try:
        # Step 1: Image to Article
        print("\n[STEP 1] Converting image notes to article...")
        article = await image_to_article(image_path, article_style)
        results["article"] = article
        print("✓ Article generated")
        
        # Step 2: Article to Email
        print("\n[STEP 2] Sending article via email...")
        email_result = await article_to_email(article)
        results["email"] = email_result
        print("✓ Email sent")
        
        results["status"] = "success"
        print("\n" + "=" * 70)
        print("✓ END-TO-END PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 70)
        
    except Exception as e:
        results["status"] = "error"
        results["error"] = str(e)
        print(f"\n✗ Pipeline failed: {e}")
    
    return results


__all__ = [
    "image_to_article",
    "article_to_email",
    "end_to_end_pipeline",
]
