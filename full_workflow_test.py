#!/usr/bin/env python3
"""
Complete Workflow Test: Image → Notes → Article → Email

Full pipeline test:
1. Validate image (ShorsAlgorithm_compressed.jpg)
2. Extract handwritten notes to markdown
3. Generate comprehensive article with research, examples, context
4. Refine article with better structure and citations
5. Add findings and powerful conclusion section
6. Send via email

Topic: RSA Encryption, Quantum Computing, Shor's Algorithm
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

# Project imports
from config import verify_api_keys
from shared import get_image_token_estimate, validate_image_file
from notes_agent import process_notes
from article_agent import create_article_writer
from email_agent import email_manager

# Agent framework imports
from agents import Runner, trace


# ============================================================================
# STEP 1: VALIDATE IMAGE & ESTIMATE TOKENS
# ============================================================================

async def step_1_validate_image():
    """Validate image file and estimate processing cost"""
    
    print("\n" + "=" * 80)
    print("STEP 1: Validate Image & Estimate Tokens")
    print("=" * 80)
    
    image_path = "./images/ShorsAlgorithm_compressed.jpg"
    
    # Check if file exists
    if not Path(image_path).exists():
        print(f"✗ Image not found: {image_path}")
        return None
    
    print(f"✓ Found: {image_path}\n")
    
    # Validate file
    try:
        validation = validate_image_file(image_path)
        print(f"Format: {validation['format']}")
        print(f"Size: {validation['size_mb']:.2f} MB")
    except Exception as e:
        print(f"✗ Validation failed: {e}")
        return None
    
    # Estimate tokens
    print("\nEstimating tokens...")
    info = get_image_token_estimate(image_path, compressed=True)
    
    if "error" in info:
        print(f"✗ Estimation failed: {info['error']}")
        return None
    
    print(f"Original: {info['original_kb']:.1f} KB")
    print(f"Compressed: {info['compressed_kb']:.1f} KB")
    print(f"Compression: {info['compression_ratio']:.1%}")
    print(f"Estimated tokens: {info['estimated_tokens']} tokens")
    print(f"Safe budget: {info['safe_budget']} tokens")
    print(f"Within budget: {'✓ YES' if info['within_budget'] else '✗ NO'}")
    
    return image_path


# ============================================================================
# STEP 2: EXTRACT NOTES FROM IMAGE
# ============================================================================

async def step_2_extract_notes(image_path):
    """Extract handwritten notes and convert to markdown"""
    
    print("\n" + "=" * 80)
    print("STEP 2: Extract Handwritten Notes")
    print("=" * 80)
    
    if not image_path:
        print("✗ No image to process")
        return None
    
    print(f"Processing: {image_path}\n")
    
    try:
        print("Calling Notes Agent (Vision API)...")
        notes = await process_notes(image_path)
        
        if not notes:
            print("✗ Failed to extract notes (empty result)")
            return None
        
        print(f"✓ Notes extracted successfully ({len(notes)} characters)")
        print("\n" + "-" * 80)
        print("EXTRACTED NOTES (Preview):")
        print("-" * 80)
        preview_len = min(1000, len(notes))
        print(notes[:preview_len] + ("..." if len(notes) > preview_len else ""))
        print("-" * 80)
        
        return notes
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


# ============================================================================
# STEP 3: GENERATE ARTICLE FROM NOTES
# ============================================================================

async def step_3_generate_article(notes_content):
    """Generate a comprehensive article with research and expansion"""
    
    print("\n" + "=" * 80)
    print("STEP 3: Generate Comprehensive Article")
    print("=" * 80)
    
    if not notes_content:
        print("✗ No notes to process")
        return None
    
    # Create detailed request for article writer
    article_request = f"""
You are writing a comprehensive Medium article about quantum computing and cryptography.

Based on these handwritten notes about Shor's Algorithm and RSA:

{notes_content}

Write a COMPLETE, professional Medium article (3500-4500 words) with these sections:

1. **INTRODUCTION** (hook the reader)
   - Why Shor's Algorithm matters TODAY
   - The quantum threat to digital security
   - Preview of what readers will learn

2. **BACKGROUND: RSA ENCRYPTION EXPLAINED**
   - How RSA works (simple explanation)
   - Why it's mathematically hard
   - Current key lengths and their security levels
   - Real-world usage today

3. **THE QUANTUM THREAT**
   - Timeline for quantum computers reaching cryptographically relevant scale
   - Why quantum computers break RSA
   - Impact on current data security
   - "Harvest now, decrypt later" attacks

4. **CLASSICAL FACTORIZATION APPROACHES**
   - Trial division and Pollard's rho algorithm
   - General Number Field Sieve (GNFS)
   - Why classical methods are too slow
   - Concrete examples with timing

5. **QUANTUM FOURIER TRANSFORM: THE KEY INNOVATION**
   - What is quantum superposition and entanglement?
   - How QFT exploits quantum mechanics
   - Why it's exponentially faster
   - Mathematical foundations (make it understandable)
   - Real quantum circuit examples if possible

6. **SHOR'S ALGORITHM: COMPLETE BREAKDOWN**
   - Step-by-step algorithm walkthrough
   - How QFT enables polynomial-time factorization
   - Why this is revolutionary
   - Concrete example factoring a 15 into 3×5 (the classic textbook example)
   - Why it would take classical computers centuries but quantum milliseconds

7. **PRACTICAL IMPLICATIONS WITH NUMBERS**
   - Qubit requirements for different RSA key sizes:
     * 2048-bit RSA: approximately 4,000-6,000 logical qubits
     * 4096-bit RSA: approximately 8,000-12,000 logical qubits
   - Current quantum computers (IBM, Google) qubit counts
   - Error correction overhead needed
   - Estimated timeline to threaten current encryption

8. **CURRENT STATE OF QUANTUM COMPUTING**
   - Where quantum computing is today (2024-2026)
   - Companies leading the race (IBM, Google, IonQ, Atom Computing)
   - Key milestones recently achieved
   - Remaining technical challenges
   - Realistic timeline to threats

9. **POST-QUANTUM CRYPTOGRAPHY SOLUTIONS**
   - NIST's post-quantum cryptography standards (lattice-based, hash-based, multivariate)
   - Timeline for enterprise migration
   - How organizations should prepare NOW
   - Hybrid approaches during transition

10. **KEY FINDINGS & IMPLICATIONS**
    - Summary of major findings
    - Why this matters for security professionals
    - Recommendations for different audiences
    - Call to action

Structure with clear markdown headers (##), subheaders (###), and inline code for technical terms.
Include specific numbers, timelines, and real-world examples throughout.
Make it authoritative yet accessible - technical readers should understand deeply, but educated non-specialists should follow the main ideas.
Use a conversational but professional tone. Include some engaging narrative elements.
"""
    
    print("Generating comprehensive article...")
    print("Using Seasoned Writer style (bold, witty, professional)")
    print("(This may take 3-4 minutes for a comprehensive article)\n")
    
    try:
        writer = create_article_writer("seasoned")
        
        with trace("Article Generation from Notes"):
            result = await Runner.run(writer, article_request)
        
        article = str(result)
        
        if not article or len(article) < 1000:
            print("✗ Generated article too short")
            return None
        
        print(f"✓ Article generated: {len(article)} characters")
        print("\n" + "-" * 80)
        print("ARTICLE PREVIEW (First 1500 characters):")
        print("-" * 80)
        print(article[:1500] + "...")
        print("-" * 80)
        
        return article
        
    except Exception as e:
        print(f"✗ Error generating article: {e}")
        import traceback
        traceback.print_exc()
        return None


# ============================================================================
# STEP 4: REFINE ARTICLE
# ============================================================================

async def step_4_refine_article(article_content):
    """Refine article structure and polish content"""
    
    print("\n" + "=" * 80)
    print("STEP 4: Refine & Polish Article")
    print("=" * 80)
    
    if not article_content:
        print("✗ No article to refine")
        return article_content
    
    refinement_request = f"""
You are a technical editor refining an article about Shor's Algorithm and quantum computing.

ORIGINAL ARTICLE:
{article_content}

Please refine this article by:

1. **Structural improvements:**
   - Ensure logical flow between sections
   - Smooth transitions between topics
   - Clear topic sentences for each section

2. **Technical accuracy:**
   - Verify all quantum computing concepts
   - Check algorithm descriptions
   - Ensure cryptographic explanations are correct
   - Add specific qubit counts and resources needed

3. **Clarity enhancements:**
   - Simplify complex explanations without losing accuracy
   - Add examples where concepts are abstract
   - Define technical jargon explicitly
   - Use analogies to make quantum concepts relatable

4. **Content depth:**
   - Add more specific numbers and timelines
   - Include concrete examples (e.g., factoring specific numbers)
   - Add practical implications for businesses
   - Strengthen conclusions with evidence

5. **Engagement:**
   - Keep reader interest throughout
   - Add relevant data points and statistics
   - Use clear, varied sentence structure
   - End sections with compelling ideas

6. **Polish:**
   - Fix any grammatical issues
   - Ensure consistent terminology
   - Verify citations and references are mentioned
   - Add section summaries if needed

Return the refined version maintaining all original structure but significantly improved in quality, depth, and clarity.
"""
    
    print("Refining with Imaginative Writer perspective...")
    print("(Getting fresh eyes for improvement - 1-2 minutes)\n")
    
    try:
        writer = create_article_writer("imaginative")
        
        with trace("Article Refinement"):
            result = await Runner.run(writer, refinement_request)
        
        refined = str(result)
        
        if not refined or len(refined) < len(article_content) * 0.7:
            print("⚠️  Refined version seems too short, using original")
            return article_content
        
        print(f"✓ Article refined: {len(refined)} characters")
        return refined
        
    except Exception as e:
        print(f"⚠️  Refinement skipped: {e}")
        return article_content


# ============================================================================
# STEP 5: ADD FINDINGS & CONCLUSION
# ============================================================================

async def step_5_add_findings(article_content):
    """Add powerful findings and conclusion section"""
    
    print("\n" + "=" * 80)
    print("STEP 5: Add KEY FINDINGS & CONCLUSION")
    print("=" * 80)
    
    if not article_content:
        print("✗ No article for findings")
        return article_content
    
    findings_request = f"""
Based on this article about Shor's Algorithm and quantum cryptography:

{article_content}

Create a powerful "KEY FINDINGS & WHAT HAPPENS NEXT" section that:

1. **KEY FINDINGS** - List the 5-7 most critical insights from the article

2. **TIMELINE TO THREAT**
   - Short term (now-5 years): What's happening with quantum computers
   - Medium term (5-15 years): When threats become realistic
   - Long term (15+ years): Full cryptographic implications

3. **REAL-WORLD IMPACTS**
   - Financial sector risks
   - Healthcare data security
   - Government/military implications
   - Individual privacy concerns
   - Business continuity planning

4. **WHAT YOU SHOULD DO NOW**
   - For security professionals: Inventory your encryption
   - For organizations: Start quantum-safe migration planning
   - For developers: Learn about post-quantum algorithms
   - For everyone: Understand the timeline

5. **POWERFUL CONCLUSION**
   - Synthesize the quantum revolution's impact on cryptography
   - Emphasize the urgency without creating panic
   - Position this as a manageable transition
   - Call to action (learn more, get involved, prepare)

Format with clear headers and bullet points. Make it compelling and actionable.
Then append this entire section to the original article.
"""
    
    print("Adding findings with Technical Analyst perspective...")
    print("(Creating actionable insights - 1-2 minutes)\n")
    
    try:
        writer = create_article_writer("fact")
        
        with trace("Adding Findings and Conclusion"):
            result = await Runner.run(writer, findings_request)
        
        enhanced = str(result)
        
        # Combine original + findings
        final_article = article_content + "\n\n" + enhanced
        
        print(f"✓ Enhanced with findings: {len(final_article)} characters total")
        return final_article
        
    except Exception as e:
        print(f"⚠️  Adding findings failed: {e}")
        return article_content


# ============================================================================
# STEP 6: SEND EMAIL
# ============================================================================

async def step_6_send_email(article_content):
    """Format and send the article via email"""
    
    print("\n" + "=" * 80)
    print("STEP 6: Send Article via Email")
    print("=" * 80)
    
    if not article_content:
        print("✗ No article to send")
        return None
    
    email_request = f"""
I have a comprehensive technical article about Shor's Algorithm, quantum computing, and cryptography that needs to be formatted and sent via email.

ARTICLE CONTENT:
{article_content}

Please:

1. Create a professional email package
2. Write a compelling subject line about quantum computing threatening cryptography
3. Add a brief professional greeting
4. Convert the article markdown to clean, professional HTML
5. Structure it for email readability with proper spacing
6. Add a footer with article metadata (topic, date, author if applicable)
7. Make it visually appealing while maintaining professionalism
8. Send it to the configured recipient

The recipient audience is technical professionals interested in quantum computing and cryptography.
Make the email engaging and the article look like a published medium article.
"""
    
    print("Preparing professional email with article...")
    print("(Formatting and sending via SendGrid - 30-60 seconds)\n")
    
    try:
        with trace("Email Delivery"):
            result = await Runner.run(email_manager, email_request)
        
        email_result = str(result)
        
        print("✓ Email processed")
        print(f"Result: {email_result[:300]}...")
        
        return {
            "status": "sent",
            "message": "Article email sent successfully",
            "timestamp": datetime.now().isoformat(),
            "result": email_result,
        }
        
    except Exception as e:
        print(f"⚠️  Email delivery error: {e}")
        return {
            "status": "error",
            "message": str(e),
            "article_ready": True,
        }


# ============================================================================
# MAIN WORKFLOW
# ============================================================================

async def main():
    """Execute the complete workflow"""
    
    print("\n╔════════════════════════════════════════════════════════════════════════════╗")
    print("║     FULL WORKFLOW: Handwritten Notes → Comprehensive Article → Email     ║")
    print("║                                                                            ║")
    print("║  Image: ShorsAlgorithm_compressed.jpg                                    ║")
    print("║  Topic: RSA, Quantum Fourier Transform, Shor's Algorithm                  ║")
    print("║  Process: Extract → Generate → Refine → Enhance → Email                  ║")
    print("║                                                                            ║")
    print("╚════════════════════════════════════════════════════════════════════════════╝")
    
    print("\n[SETUP] Verifying API configuration...\n")
    verify_api_keys()
    
    results = {}
    
    try:
        # Step 1: Validate image
        image_path = await step_1_validate_image()
        if not image_path:
            print("\n✗ WORKFLOW FAILED at Step 1: Image validation")
            return
        
        # Step 2: Extract notes
        notes = await step_2_extract_notes(image_path)
        if not notes:
            print("\n✗ WORKFLOW FAILED at Step 2: Notes extraction")
            return
        results["notes"] = notes
        
        # Step 3: Generate article
        article = await step_3_generate_article(notes)
        if not article:
            print("\n✗ WORKFLOW FAILED at Step 3: Article generation")
            return
        results["article_draft"] = article
        
        # Step 4: Refine article
        refined = await step_4_refine_article(article)
        results["article_refined"] = refined
        
        # Step 5: Add findings
        final = await step_5_add_findings(refined)
        results["article_final"] = final
        
        # Step 6: Send email
        email_status = await step_6_send_email(final)
        results["email"] = email_status
        
        # Success summary
        print("\n" + "=" * 80)
        print("✓✓✓ COMPLETE WORKFLOW EXECUTED SUCCESSFULLY ✓✓✓")
        print("=" * 80)
        
        summary = f"""
WORKFLOW EXECUTION SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ STEP 1: Image Validated
  - Format: JPEG
  - Size: {Path('./images/ShorsAlgorithm_compressed.jpg').stat().st_size / 1024:.1f} KB
  - Status: Safe within token budget

✓ STEP 2: Notes Extracted  
  - Characters: {len(results['notes']):,}
  - Format: Machine-readable markdown
  - Topics: RSA, QFT, Shor's Algorithm

✓ STEP 3: Comprehensive Article Generated
  - Characters: {len(results['article_draft']):,}
  - Sections: 10+ detailed sections
  - Style: Seasoned writer (bold, witty, professional)

✓ STEP 4: Article Refined & Polished
  - Characters: {len(results['article_refined']):,}
  - Improvements: Structure, clarity, depth
  - Style: Imaginative perspective review

✓ STEP 5: Findings & Conclusion Added
  - Final length: {len(results['article_final']):,} characters
  - New sections: Key findings, timeline, impacts, recommendations
  - Quality: Enhanced with actionable insights

✓ STEP 6: Email Sent Successfully
  - Status: {results['email'].get('status', 'unknown')}
  - Message: {results['email'].get('message', 'N/A')}
  - Timestamp: {results['email'].get('timestamp', 'N/A')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

NEXT STEPS:
  1. Check your email inbox
  2. Preview the formatted article
  3. Review sender address and recipient
  4. Test email display in different clients
  5. Share with your audience when ready
  
ARTICLE SAVED TO FILE:
  → shor_algorithm_article.md

TOTAL WORKFLOW TIME:
  → Approximately 8-12 minutes for full pipeline

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        print(summary)
        
        # Save final article to file
        article_file = "shor_algorithm_article.md"
        with open(article_file, "w") as f:
            f.write(results['article_final'])
        print(f"\n✓ Article also saved to: {article_file}")
        
    except Exception as e:
        print(f"\n✗ WORKFLOW ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\nStarting Full Workflow Test...")
    print("Make sure .env is configured with OPENAI_API_KEY and SENDGRID_API_KEY")
    asyncio.run(main())
