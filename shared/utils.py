"""
Shared utility functions across all agents.
Image compression, encoding, and processing utilities.

Supported Formats: PNG, JPEG, BMP, GIF, TIFF, WEBP
Rate Limit Protection: Automatic quality adjustment and file size validation
"""

import base64
import os
from pathlib import Path
from PIL import Image


# File size and token limits to prevent rate limiting
MAX_INPUT_FILE_SIZE_MB = 20  # Max input file size (20MB is safe, will be compressed)
MAX_BASE64_SIZE_KB = 500     # Target base64 size after compression (~500KB = ~1200 tokens)
OPENAI_TPM_LIMIT = 30000    # OpenAI rate limit: 30,000 tokens per minute
ESTIMATED_TOKENS_PER_KB = 0.24  # Rough estimate: 1KB ~= 0.24 tokens (for base64)
SAFETY_MARGIN = 0.7         # Use only 70% of budget to avoid hitting limits

# Supported image formats
SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.webp'}


def validate_image_file(image_path: str) -> dict:
    """
    Validate image file before processing.
    
    Args:
        image_path: Path to image file
        
    Returns:
        Dict with validation results and metadata
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file format not supported or too large
    """
    path = Path(image_path).expanduser().resolve()
    
    if not path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    # Check file format
    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: {path.suffix}\n"
            f"Supported formats: {', '.join(SUPPORTED_FORMATS)}"
        )
    
    # Check file size
    file_size_mb = os.path.getsize(path) / (1024 * 1024)
    if file_size_mb > MAX_INPUT_FILE_SIZE_MB:
        raise ValueError(
            f"File too large: {file_size_mb:.1f}MB\n"
            f"Maximum allowed: {MAX_INPUT_FILE_SIZE_MB}MB"
        )
    
    return {
        "path": str(path),
        "format": path.suffix.lower(),
        "size_mb": file_size_mb,
        "valid": True,
    }


def compress_image(
    image_path: str,
    max_width: int = 600,
    quality: int = 55,
    auto_adjust: bool = True
) -> str:
    """
    Compress an image to reduce token size.
    
    Converts to JPEG (best compression) and scales down to reduce encoded size.
    Significantly reduces token usage when encoding to base64.
    
    Supports input formats: PNG, JPEG, BMP, GIF, TIFF, WEBP
    Always outputs JPEG (best compression ratio).
    
    Args:
        image_path: Path to image file (PNG, JPEG, BMP, GIF, TIFF, WEBP)
        max_width: Maximum width in pixels (default 600, maintains aspect ratio)
        quality: JPEG quality level 1-95 (default 55)
                 Lower = smaller file = fewer tokens
        auto_adjust: Auto-reduce quality if output too large (default True)
        
    Returns:
        Path to compressed JPEG image file
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file format unsupported or too large
        
    Example:
        >>> compressed = compress_image("notes.png", max_width=400, quality=40)
        >>> print(f"Saved: {compressed}")
    """
    path = Path(image_path).expanduser().resolve()
    
    # Validate file
    validation = validate_image_file(str(path))
    
    # Open image
    img = Image.open(path)
    original_format = path.suffix.lower()
    
    # Resize if needed (maintains aspect ratio)
    if img.width > max_width:
        ratio = max_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
    
    # Convert RGBA/transparency to RGB (required for JPEG)
    if img.mode in ('RGBA', 'LA', 'P'):
        img = img.convert('RGB')
    
    # Iteratively compress if auto_adjust enabled
    current_quality = quality
    compressed_path = path.parent / f"{path.stem}_compressed.jpg"
    
    while current_quality >= 10:
        img.save(compressed_path, format='JPEG', quality=current_quality, optimize=True)
        
        # Check size
        compressed_size_kb = os.path.getsize(compressed_path) / 1024
        
        if auto_adjust and compressed_size_kb > MAX_BASE64_SIZE_KB and current_quality > 10:
            # Reduce quality and try again
            current_quality = max(10, current_quality - 5)
            continue
        else:
            break
    
    return str(compressed_path)


def encode_image_to_base64(
    image_path: str,
    compress: bool = True,
    max_width: int = 600,
    quality: int = 55,
    check_rate_limit: bool = True
) -> tuple:
    """
    Read an image file, optionally compress it, and encode to base64.
    
    Base64 encoding multiplies data size by ~1.33x, so compression is essential
    for staying within token budgets. Default compression reduces typical 2MB PNG
    to ~100KB base64 (~240 tokens).
    
    Supports input formats: PNG, JPEG, BMP, GIF, TIFF, WEBP
    
    Args:
        image_path: Path to image file (PNG, JPEG, BMP, GIF, TIFF, WEBP)
        compress: Whether to compress image first (default True, highly recommended)
        max_width: Max width for compression (default 600px)
        quality: JPEG quality for compression (1-95, default 55)
        check_rate_limit: Check against OpenAI rate limits (default True)
        
    Returns:
        Tuple of (base64_string, file_size_in_kb, estimated_tokens)
        
    Raises:
        ValueError: If estimated tokens would exceed rate limit
        
    Example:
        >>> b64, size_kb, tokens = encode_image_to_base64("notes.png", compress=True)
        >>> print(f"Encoded: {size_kb:.1f}KB (~{tokens} tokens)")
        >>> image_url = f"data:image/jpeg;base64,{b64}"
    """
    path = Path(image_path).expanduser().resolve()
    
    # Validate file format and size
    validate_image_file(str(path))
    
    # Compress if requested (STRONGLY RECOMMENDED)
    if compress:
        path = Path(compress_image(str(path), max_width=max_width, quality=quality))
    
    # Encode to base64
    with open(path, "rb") as image_file:
        encoded = base64.standard_b64encode(image_file.read()).decode("utf-8")
    
    # Calculate sizes and tokens
    file_size_kb = len(encoded) / 1024
    estimated_tokens = int(file_size_kb * ESTIMATED_TOKENS_PER_KB)
    
    # Check rate limits
    if check_rate_limit:
        safe_budget = int(OPENAI_TPM_LIMIT * SAFETY_MARGIN)
        if estimated_tokens > safe_budget:
            raise ValueError(
                f"Estimated tokens ({estimated_tokens}) exceeds safe budget ({safe_budget})\n"
                f"File size: {file_size_kb:.1f}KB\n"
                f"Try: compress_image with lower quality or smaller max_width"
            )
    
    return encoded, file_size_kb, estimated_tokens


def process_image_notes(
    image_path: str,
    compress: bool = True,
    max_width: int = 600,
    quality: int = 55,
    additional_context: str = ""
) -> str:
    """
    Process handwritten notes from an image file with automatic compression and rate limit protection.
    
    Prepares an image for Notes Agent processing by compressing and base64 encoding.
    Includes the encoded image in a properly formatted request string.
    Automatically enforces rate limit safety margins.
    
    Supported formats: PNG, JPEG, BMP, GIF, TIFF, WEBP
    
    Args:
        image_path: Path to handwritten notes image (PNG, JPEG, BMP, GIF, TIFF, WEBP)
        compress: Whether to compress image (default True, recommended)
        max_width: Maximum width in pixels for compression (default 600)
        quality: JPEG quality for compression (default 55, lower = smaller)
        additional_context: Optional description of what to look for in image
        
    Returns:
        Request string with encoded image, ready for Notes Agent
        
    Raises:
        ValueError: If file too large or rate limit would be exceeded
        
    Example:
        >>> request = process_image_notes("math_notes.png", max_width=400, quality=40)
        >>> result = await Runner.run(notes_agent, request)
    """
    try:
        # Encode the image with compression settings and rate limit checking
        image_data, file_size, tokens = encode_image_to_base64(
            image_path,
            compress=compress,
            max_width=max_width,
            quality=quality,
            check_rate_limit=True
        )
        
        print(f"✓ Image prepared for processing")
        print(f"  File size: {file_size:.1f} KB")
        print(f"  Estimated tokens: ~{tokens}")
        
        # Create request for the agent
        request = f"""
        Please process this screenshot of handwritten notes (encoded as image).
        
        Extract and convert to machine-readable text:
        - Convert all handwritten text to typed format
        - Extract any code blocks and format with syntax highlighting
        - Describe any diagrams, drawings, or mathematical notations
        - Identify and format lists and structured content
        - Add tags and keywords
        - Preserve all structure and emphasis
        
        Image (base64): {image_data}
        
        {additional_context}
        
        Return the result as clean, professional markdown.
        """
        
        return request
    
    except (FileNotFoundError, ValueError) as e:
        print(f"✗ Error preparing image: {e}")
        raise


def get_image_token_estimate(image_path: str, compressed: bool = True) -> dict:
    """
    Estimate token usage for an image based on its size.
    
    Uses formula: estimated_tokens = encoded_size_kb * 0.24
    
    Args:
        image_path: Path to image file (supports PNG, JPEG, BMP, GIF, TIFF, WEBP)
        compressed: Whether to estimate compressed size (default True)
        
    Returns:
        Dict with:
        - original_kb: Original file size
        - compressed_kb: Size after compression  
        - estimated_tokens: Estimated token count for Vision API
        - compression_ratio: Compression efficiency (compressed/original)
        - within_budget: Boolean indicating if within rate limit budget
        
    Raises:
        ValueError: If file format unsupported or too large
    """
    path = Path(image_path).expanduser().resolve()
    
    # Validate file
    validate_image_file(str(path))
    
    original_kb = os.path.getsize(path) / 1024
    
    if compressed:
        try:
            b64, compressed_kb, estimated_tokens = encode_image_to_base64(
                str(path),
                compress=True,
                check_rate_limit=False  # Don't raise error, just estimate
            )
            safe_budget = int(OPENAI_TPM_LIMIT * SAFETY_MARGIN)
            return {
                "original_kb": original_kb,
                "compressed_kb": compressed_kb,
                "estimated_tokens": estimated_tokens,
                "compression_ratio": compressed_kb / original_kb,
                "safe_budget": safe_budget,
                "within_budget": estimated_tokens <= safe_budget,
            }
        except Exception as e:
            return {"error": str(e)}
    else:
        # For uncompressed, estimate base64 encoded size (~1.33x)
        estimated_kb = original_kb * 1.33
        estimated_tokens = int(estimated_kb * ESTIMATED_TOKENS_PER_KB)
        safe_budget = int(OPENAI_TPM_LIMIT * SAFETY_MARGIN)
        return {
            "original_kb": original_kb,
            "estimated_kb": estimated_kb,
            "estimated_tokens": estimated_tokens,
            "safe_budget": safe_budget,
            "within_budget": estimated_tokens <= safe_budget,
        }
