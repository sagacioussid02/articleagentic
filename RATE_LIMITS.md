"""
RATE LIMIT & FILE SIZE PROTECTION - Quick Reference

OpenAI Rate Limit Protection Features
"""

# ============================================================================
# SUPPORTED FILE FORMATS
# ============================================================================

"""
✅ PNG  - Original handwritten note screenshots
✅ JPEG - Pre-compressed images (fastest)
✅ BMP  - Windows bitmap format
✅ GIF  - Animated or static graphics
✅ TIFF - High-quality scans
✅ WEBP - Modern compressed format

All formats automatically converted to JPEG for best compression.
"""

# ============================================================================
# FILE SIZE LIMITS
# ============================================================================

"""
INPUT FILE SIZE LIMITS:
  Max input file:        20 MB (enforced)
  Typical notes image:   500 KB - 5 MB

COMPRESSED OUTPUT:
  Target size:           ~500 KB
  Auto-adjust:           Yes (reduces quality if needed)
  Estimated tokens:      ~100-240 tokens
  
  Safe budget:           21,000 tokens (70% of 30,000 TPM)
  Allows for:            5-10 concurrent requests
"""

# ============================================================================
# EXAMPLE 1: Check File Before Processing
# ============================================================================

"""
from shared import get_image_token_estimate

# Estimate tokens WITHOUT processing
info = get_image_token_estimate("large_notes.png", compressed=True)

print(f"Original: {info['original_kb']:.1f} KB")
print(f"Compressed: {info['compressed_kb']:.1f} KB")
print(f"Estimated tokens: {info['estimated_tokens']}")
print(f"Within budget: {info['within_budget']}")  # Boolean
print(f"Safe limit: {info['safe_budget']} tokens")
"""

# ============================================================================
# EXAMPLE 2: Automatic Rate Limit Protection
# ============================================================================

"""
from shared import encode_image_to_base64

# This WILL raise ValueError if exceeds safe budget
try:
    b64, size_kb, tokens = encode_image_to_base64(
        "notes.png",
        compress=True,
        max_width=400,
        quality=40,
        check_rate_limit=True  # DEFAULT: enforces safety
    )
    print(f"✓ Safe to process: {tokens} tokens (within {21000} limit)")
except ValueError as e:
    print(f"✗ Would exceed rate limit: {e}")
    print("  Try reducing quality or max_width")
"""

# ============================================================================
# EXAMPLE 3: Bypass Rate Limit Checking (Advanced Users Only)
# ============================================================================

"""
from shared import encode_image_to_base64

# Disable checking if you manage your own rate limit budget
b64, size_kb, tokens = encode_image_to_base64(
    "notes.png",
    compress=True,
    check_rate_limit=False  # EXPERT MODE: You're responsible for limits
)

# Now YOU must track: Don't exceed 30,000 tokens/minute!
"""

# ============================================================================
# EXAMPLE 4: Custom Compression Settings for Large Files
# ============================================================================

"""
from shared import encode_image_to_base64

# If you have a large image:
try:
    b64, size_kb, tokens = encode_image_to_base64(
        "large_lecture_notes.png",
        compress=True,
        max_width=400,  # Default: good balance
        quality=40,     # Default: recommended value
        check_rate_limit=True
    )
except ValueError as e:
    # If it fails, try more aggressive compression:
    b64, size_kb, tokens = encode_image_to_base64(
        "large_lecture_notes.png",
        compress=True,
        max_width=300,  # Smaller ← REDUCE THIS FIRST
        quality=30,     # Lower  ← OR THIS IF STILL TOO LARGE
        check_rate_limit=True
    )

print(f"Successfully compressed to {tokens} tokens")
"""

# ============================================================================
# EXAMPLE 5: Handling File Format Errors
# ============================================================================

"""
from shared import validate_image_file

# Validate file BEFORE encoding (faster error detection)
try:
    validation = validate_image_file("notes.pdf")  # Wrong format!
except ValueError as e:
    print(f"Error: {e}")
    # Supported formats: .png, .jpg, .jpeg, .bmp, .gif, .tiff, .webp

# Or validate before encoding:
try:
    validation = validate_image_file("notes.png")
    print(f"✓ Format: {validation['format']}")
    print(f"✓ Size: {validation['size_mb']:.1f} MB")
except FileNotFoundError:
    print("File not found")
except ValueError:
    print("Unsupported format or too large")
"""

# ============================================================================
# EXAMPLE 6: Processing Multiple Images Safely
# ============================================================================

"""
from shared import get_image_token_estimate
from notes_agent import process_notes

image_files = ["notes1.png", "notes2.jpeg", "notes3.png"]

# Check budget for all images first
total_tokens = 0
for img in image_files:
    info = get_image_token_estimate(img, compressed=True)
    if "estimated_tokens" in info:
        total_tokens += info['estimated_tokens']
        print(f"{img}: {info['estimated_tokens']} tokens")

print(f"\nTotal: {total_tokens} tokens")
print(f"Safe: {total_tokens <= 21000}")  # Must be True!

# Process only if safe
if total_tokens <= 21000:
    for img in image_files:
        result = await process_notes(img)
        print(f"✓ Processed {img}")
else:
    print("✗ Total tokens exceed safe budget!")
    print("  Process images in batches or wait for TPM to reset")
"""

# ============================================================================
# RATE LIMIT CONSTANTS (configurable in shared/utils.py)
# ============================================================================

"""
Edit these in shared/utils.py to customize:

MAX_INPUT_FILE_SIZE_MB = 20   # Max file size allowed (sensible: 10-50 MB)
MAX_BASE64_SIZE_KB = 500      # Target compressed size (sensible: 300-800 KB)
OPENAI_TPM_LIMIT = 30000      # Your TPM limit (check your OpenAI plan)
SAFETY_MARGIN = 0.7           # Use 70% of budget (sensible: 0.5-0.8)

Example: Increase limits for better image quality
  MAX_INPUT_FILE_SIZE_MB = 50      # Allow larger inputs
  MAX_BASE64_SIZE_KB = 1000        # Target 1 MB
  SAFETY_MARGIN = 0.8              # Use 80% of budget
"""

# ============================================================================
# TROUBLESHOOTING RATE LIMIT ERRORS
# ============================================================================

"""
ERROR: ValueError - Estimated tokens (25000) exceeds safe budget (21000)

SOLUTION 1: Reduce width
  encode_image_to_base64("notes.png", max_width=300)  # vs default 600

SOLUTION 2: Reduce quality  
  encode_image_to_base64("notes.png", quality=25)     # vs default 55

SOLUTION 3: Split into smaller images
  - Crop large images into multiple smaller ones
  - Process each separately

SOLUTION 4: Check file size first
  info = get_image_token_estimate("notes.png")
  if info['within_budget']:
      process()

SOLUTION 5: Wait for rate limit to reset
  - By default: resets every 60 seconds
  - Check OpenAI dashboard for your exact timing
"""

# ============================================================================
# HOW COMPRESSION WORKS
# ============================================================================

"""
Original:    2.5 MB PNG
     ↓ Resize to 400px width
Resized:     800 KB JPEG (quality 40)  
     ↓ Base64 encode
Encoded:     ~1.1 MB base64 (~264 tokens)
     ↓ Sent to Vision API
Safe:        ✓ Under 21,000 token budget

Formula:
  encoded_tokens ≈ base64_size_kb × 0.24
  
With defaults (400px, quality 40):
  ~500 KB base64 = ~120 tokens for image
  Can do 175 images in one minute safely!
  (21,000 tokens ÷ 120 tokens per image)
"""

print(__doc__)
