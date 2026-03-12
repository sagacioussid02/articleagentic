# AI Agents Project - Modular Architecture

Convert handwritten notes to machine-readable text, generate Medium articles, and send them via email.

## Project Structure

```
├── config/              # API clients and agent prompts
│   ├── __init__.py
│   ├── models.py        # OpenAI, Gemini, Claude clients
│   └── prompts.py       # All agent instructions
│
├── shared/              # Shared utilities
│   ├── __init__.py
│   └── utils.py         # Image compression, encoding, helpers
│
├── notes_agent/         # Handwriting recognition agent
│   ├── __init__.py
│   ├── agent.py         # Vision API processor
│   └── compress.py      # Image compression (via shared/)
│
├── article_agent/       # Article generation agents
│   ├── __init__.py
│   ├── writers.py       # Three writing styles
│   └── distributor.py   # Article orchestrator
│
├── email_agent/         # Email delivery agent
│   ├── __init__.py
│   └── sender.py        # SendGrid integration
│
├── workflows/           # End-to-end pipelines
│   ├── __init__.py
│   └── workflows.py     # Image→Article→Email workflows
│
└── tests/               # Integration tests (create as needed)
```

## Agents

### 1. Notes Agent
Converts handwritten notes from images to clean markdown.

**Features:**
- Vision API-based handwriting recognition
- Image compression (99% token reduction)
- Code block extraction
- Diagram description

**Usage:**
```python
from notes_agent import process_notes

result = await process_notes("notes.png")
print(result)  # Markdown output
```

### 2. Article Agents
Generates Medium articles with three distinct writing styles.

**Writing Styles:**
- **Seasoned (GPT-4o)**: Bold, witty, professional with storytelling
- **Imaginative (Gemini)**: Speculative, thought-provoking, curious
- **Analyst (Claude)**: Fact-driven, concise, technical

**Usage:**
```python
from article_agent import create_article_writer

seasoned = create_article_writer("seasoned")
# Use as tool or with Runner.run()
```

### 3. Email Agent
Formats articles and sends via SendGrid.

**Pipeline:**
1. Subject line generation
2. HTML conversion
3. SendGrid delivery

**Usage:**
```python
from email_agent import email_manager
from agents import Runner

result = await Runner.run(email_manager, "Send this article...")
```

## Workflows

### Image to Article
```python
from workflows import image_to_article

article = await image_to_article(
    "notes.png",
    article_style="seasoned"  # or "imaginative", "fact"
)
```

### Article to Email
```python
from workflows import article_to_email

result = await article_to_email(article_content)
```

### End-to-End Pipeline
```python
from workflows import end_to_end_pipeline

result = await end_to_end_pipeline("notes.png", article_style="imaginative")
# Returns: {status, article, email, ...}
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Required
OPENAI_API_KEY=sk-...

# Optional (for additional models)
GOOGLE_API_KEY=...
ANTHROPIC_API_KEY=...

# For email sending
SENDGRID_API_KEY=...
FROM_EMAIL=your-email@example.com
TO_EMAIL=recipient@example.com
```

### Image Processing Configuration

Rate limit and file size constraints (in `shared/utils.py`):

```python
MAX_INPUT_FILE_SIZE_MB = 20  # Max input file size (enforced)
MAX_BASE64_SIZE_KB = 500     # Target compressed size (auto-adjusts quality)
OPENAI_TPM_LIMIT = 30000    # OpenAI rate limit: 30,000 tokens/min
SAFETY_MARGIN = 0.7         # Use only 70% of budget (safe margin)

# Quality auto-adjustment: If compressed output exceeds MAX_BASE64_SIZE_KB,
# quality is automatically reduced to stay within bounds
```

**Why These Limits?**
- **20 MB input limit**: Prevents resource exhaustion, very conservative (most images < 5MB)
- **500 KB compressed target**: ~240 tokens (safe within budget)
- **70% safety margin**: Allows for agent responses (~2000 tokens) without hitting limits
- **70% of 30K TPM**: Safe for even 5-10 concurrent image processing requests

### Verify Configuration

```python
from config import verify_api_keys
verify_api_keys()
```

## Image Processing

Images are automatically compressed to reduce token usage:

**Supported Formats:**
- ✅ PNG (recommended)
- ✅ JPEG (fast, already compressed)
- ✅ BMP, GIF, TIFF, WEBP (all supported)

**Default Compression:**
- Max width: 400 pixels (maintains aspect ratio)
- JPEG quality: 40 (1-95 scale)
- Auto-adjust: Quality automatically reduced if file too large
- Result: ~99% token reduction (from ~150K to ~500 tokens)
- Max file size limit: 20 MB input (enforced before compression)

**File Size & Rate Limit Protection:**
```
Input file size:     Max 20 MB (enforced)
Compressed output:   Target ~500 KB (auto-adjusts quality)
Base64 encoded:      ~500-600 KB
Estimated tokens:    ~100-240 tokens (well within budget)
Safe budget:         21,000 tokens (70% of 30,000 TPM limit)
```

**Custom Compression:**
```python
from shared import encode_image_to_base64

# With rate limit checking (default)
base64_data, size_kb, tokens = encode_image_to_base64(
    "notes.jpeg",
    compress=True,
    max_width=400,
    quality=40,
    check_rate_limit=True
)

print(f"Encoded size: {size_kb:.1f} KB")
print(f"Estimated tokens: {tokens} (safe={tokens < 21000})")
```

**Token Estimation:**
```python
from shared import get_image_token_estimate

info = get_image_token_estimate("notes.png", compressed=True)
print(f"Original: {info['original_kb']:.1f} KB")
print(f"Compressed: {info['compressed_kb']:.1f} KB")
print(f"Tokens: {info['estimated_tokens']} (within_budget={info['within_budget']})")
print(f"Compression: {info['compression_ratio']:.1%}")
```

## Usage Examples

### Example 1: Process Notes Image
```python
from notes_agent import process_notes

notes = await process_notes("handwritten_notes.png")
print(notes)
# Outputs clean markdown with extracted content
```

### Example 2: Generate Article from Notes
```python
from workflows import image_to_article

article = await image_to_article(
    "quantum_notes.png",
    article_style="imaginative"
)
print(article)
# Outputs complete Medium article
```

### Example 3: Complete Pipeline
```python
from workflows import end_to_end_pipeline

result = await end_to_end_pipeline("lecture_notes.png")
# result['status'] → 'success' or 'error'
# result['article'] → Generated article
# result['email'] → Delivery status
```

## API Models

**Supported Models:**

| Model | Provider | Speed | Cost | Use Case |
|-------|----------|-------|------|----------|
| gpt-4o-mini | OpenAI | ⚡⚡ | 💰 | Default for most agents |
| gpt-4o | OpenAI | ⚡ | 💰💰 | High quality articles |
| gemini-2.0-flash | Google | ⚡⚡⚡ | 💰 | Imaginative writing |
| claude-3-5-sonnet | Anthropic | ⚡ | 💰💰 | Technical analysis |

## Troubleshooting

### Email Not Sending
```
Error 403 - Forbidden
```
**Solution:** Check SendGrid API key has "Mail Send" permission:
1. Go to SendGrid Dashboard
2. Settings → API Keys
3. Edit API key
4. Enable "Mail Send" under Scopes
5. Save and reload

### Images Not Processing
```
FileNotFoundError: Image not found
```
**Solution:** Use absolute paths or ensure image files exist:
```python
from pathlib import Path
image_path = Path("notes.png").expanduser().resolve()
result = await process_notes(str(image_path))
```

### File Too Large
```
ValueError: File too large: 25.5MB
Maximum allowed: 20MB
```
**Solution:** 
- Compress the image before upload, OR
- Reduce image resolution, OR
- Split into multiple images

### Rate Limit Exceeded
```
ValueError: Estimated tokens (25000) exceeds safe budget (21000)
```
**Solution:** Reduce compression quality:
```python
# Use lower quality for very large images
encode_image_to_base64(
    "notes.png",
    compress=True,
    max_width=300,     # Smaller width
    quality=20,        # Lower quality
    check_rate_limit=True
)
```

**Understanding Rate Limits:**
- OpenAI limit: 30,000 tokens per minute (TPM)
- Safe budget: 21,000 tokens (70% safety margin)
- Compressed image: ~100-240 tokens
- Article generation: ~500-2000 tokens
- Plan ahead for multiple images in quick succession

## Performance

**Typical Processing Times:**
- Image compression: < 1 second
- Vision API call: 30-60 seconds
- Article generation: 60-120 seconds
- Email sending: < 5 seconds
- **Total pipeline: ~2-3 minutes**

**Token Usage:**
- Notes image (compressed): ~500 tokens
- Article generation: ~500-2000 tokens
- Email formatting: ~500 tokens
- **Total: ~3000 tokens per end-to-end pipeline**

## Contributing

To add new features:

1. **New agent**: Create in appropriate module, inherit from `Agent`
2. **New workflow**: Add to `workflows/`
3. **New utility**: Add to `shared/utils.py`
4. **New prompt**: Add to `config/prompts.py`

## Project Info

```python
from myagents import print_project_info
print_project_info()
```

## License

This project is part of the AI Agents learning curriculum.

## Support

For issues or questions:
1. Check `.env` configuration
2. Verify API keys are valid
3. Run `verify_api_keys()` to check setup
4. Review error messages for specific guidance
