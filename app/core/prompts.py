"""
Prompt templates for OpenAI content generation.
These templates provide structured, consistent prompts for generating social media content.
"""

from typing import Dict, Any, Optional


def get_content_generation_prompt(
    platform: str,
    platform_config: Dict[str, Any],
    vibe: str,
    transcript: str,
    special_instructions: Optional[str] = None,
    episode_metadata: Optional[Dict[str, Any]] = None
) -> str:
    """
    Generate a structured prompt for content generation.
    
    Args:
        platform: Platform identifier (e.g., "instagram", "tiktok")
        platform_config: Platform configuration with deliverables
        vibe: Content vibe/tone
        transcript: Podcast transcript text
        special_instructions: Optional special instructions
        episode_metadata: Optional episode metadata
    
    Returns:
        Complete prompt string for OpenAI
    """
    
    deliverables = platform_config["deliverables"]
    platform_name = platform_config["platform"]
    content_type = platform_config["content_type"]
    
    # Base prompt template
    prompt = f"""You are an expert social media content creator specializing in converting podcast transcripts into engaging, platform-optimized content.

TASK: Generate {platform_name} content based on the provided podcast transcript.

PLATFORM: {platform_name}
CONTENT TYPE: {content_type}
VIBE/TONE: {vibe}

REQUIRED DELIVERABLES:
"""
    
    # Add deliverables list
    for i, deliverable in enumerate(deliverables, 1):
        prompt += f"{i}. {deliverable}\n"
    
    # Add special instructions if provided
    if special_instructions:
        prompt += f"\nSPECIAL INSTRUCTIONS:\n{special_instructions}\n"
    
    # Add episode metadata if provided
    if episode_metadata:
        prompt += "\nEPISODE METADATA:\n"
        if episode_metadata.get("episode_title"):
            prompt += f"- Title: {episode_metadata['episode_title']}\n"
        if episode_metadata.get("episode_date"):
            prompt += f"- Date: {episode_metadata['episode_date']}\n"
        if episode_metadata.get("duration"):
            prompt += f"- Duration: {episode_metadata['duration']} seconds\n"
    
    # Add transcript
    prompt += f"\nPODCAST TRANSCRIPT:\n{transcript}\n"
    
    # Add output format instructions
    prompt += f"\nOUTPUT REQUIREMENTS:\n"
    prompt += "Return ONLY valid JSON with the following structure:\n"
    
    # Build JSON structure example
    json_structure = {}
    for deliverable in deliverables:
        # Some deliverables are arrays (like TikTok Clip Ideas and Captions)
        if deliverable in ["Clip Ideas", "Captions"]:
            json_structure[deliverable] = ["string1", "string2"]
        else:
            json_structure[deliverable] = "string"
    
    import json
    prompt += json.dumps(json_structure, indent=2)
    
    prompt += "\n\nIMPORTANT:\n"
    prompt += "- Return ONLY valid JSON, no markdown formatting, no code blocks\n"
    prompt += "- Ensure all content is engaging, platform-appropriate, and matches the specified vibe\n"
    prompt += "- Content should be optimized for the target platform's audience and format\n"
    prompt += "- Use appropriate emojis and formatting where suitable for the platform\n"
    
    return prompt


def get_system_message() -> str:
    """Get the system message for OpenAI chat completion."""
    return """You are an expert social media content creator specializing in converting podcast transcripts into engaging, platform-optimized content. 

Your expertise includes:
- Understanding platform-specific content formats and best practices
- Adapting content tone and style to match different vibes (educational, funny, motivational, etc.)
- Creating engaging captions, hashtags, and content that drives engagement
- Optimizing content for each platform's unique audience and algorithm

Always return valid JSON only, no markdown formatting, no code blocks."""


def get_blog_writeups_prompt(
    transcript: str,
    writeup_length: str,
    summary_tone: str,
    writeup_perspective: str,
    special_instructions: Optional[str] = None,
    episode_metadata: Optional[Dict[str, Any]] = None
) -> str:
    """
    Generate a structured prompt for blog writeups generation.
    
    Args:
        transcript: Podcast transcript text
        writeup_length: "short" (300-500), "medium" (600-800), or "long" (1000+)
        summary_tone: "personal", "formal", or "casual"
        writeup_perspective: "first" or "third"
        special_instructions: Optional special instructions
        episode_metadata: Optional episode metadata
    
    Returns:
        Complete prompt string for OpenAI
    """
    
    # Map writeup lengths to word counts
    length_guidelines = {
        "short": "300-500 words",
        "medium": "600-800 words",
        "long": "1000+ words"
    }
    
    word_count_target = length_guidelines.get(writeup_length, "600-800 words")
    
    prompt = f"""You are an expert content writer specializing in converting podcast transcripts into engaging blog articles and episode notes.

TASK: Generate three types of content from the provided podcast transcript:
1. Blog Short - A concise summary article
2. Article Full - A comprehensive article
3. Episode Notes - Structured show notes with key topics, takeaways, and timestamps

CONTENT SPECIFICATIONS:
- Writeup Length: {writeup_length} ({word_count_target})
- Summary Tone: {summary_tone}
- Writeup Perspective: {writeup_perspective} person

REQUIRED DELIVERABLES:

1. BLOG SHORT:
   - Title: Engaging, SEO-friendly title
   - Content: Concise article ({word_count_target})
   - Word Count: Approximate word count

2. ARTICLE FULL:
   - Title: Comprehensive, SEO-optimized title
   - Content: Full detailed article (should be longer than blog_short, around {word_count_target if writeup_length != "short" else "600-800 words"})
   - Word Count: Approximate word count

3. EPISODE NOTES:
   - Title: Episode show notes title
   - Content: Summary of the episode
   - Key Topics: Array of 3-5 main topics discussed (e.g., ["Topic 1", "Topic 2", "Topic 3"])
   - Key Takeaways: Array of 3-5 key insights/lessons (e.g., ["Takeaway 1", "Takeaway 2", "Takeaway 3"])
   - Timestamps: Array of timestamp objects with time and topic (e.g., [{{"time": "00:00", "topic": "Introduction"}}, {{"time": "05:30", "topic": "Main Discussion"}}])

"""
    
    # Add special instructions if provided
    if special_instructions:
        prompt += f"SPECIAL INSTRUCTIONS:\n{special_instructions}\n\n"
    
    # Add episode metadata if provided
    if episode_metadata:
        prompt += "EPISODE METADATA:\n"
        if episode_metadata.get("episode_title"):
            prompt += f"- Title: {episode_metadata['episode_title']}\n"
        if episode_metadata.get("episode_date"):
            prompt += f"- Date: {episode_metadata['episode_date']}\n"
        if episode_metadata.get("duration"):
            prompt += f"- Duration: {episode_metadata['duration']} seconds\n"
        prompt += "\n"
    
    # Add transcript
    prompt += f"PODCAST TRANSCRIPT:\n{transcript}\n"
    
    # Add output format instructions
    prompt += "\nOUTPUT REQUIREMENTS:\n"
    prompt += "Return ONLY valid JSON with the following structure:\n"
    
    import json
    json_structure = {
        "blog_short": {
            "title": "string",
            "content": "string",
            "word_count": 0
        },
        "article_full": {
            "title": "string",
            "content": "string",
            "word_count": 0
        },
        "episode_notes": {
            "title": "string",
            "content": "string",
            "key_topics": ["string"],
            "key_takeaways": ["string"],
            "timestamps": [
                {
                    "time": "00:00",
                    "topic": "string"
                }
            ]
        }
    }
    
    prompt += json.dumps(json_structure, indent=2)
    
    prompt += "\n\nIMPORTANT:\n"
    prompt += "- Return ONLY valid JSON, no markdown formatting, no code blocks\n"
    prompt += f"- Use {summary_tone} tone throughout all content\n"
    prompt += f"- Write in {writeup_perspective} person perspective\n"
    prompt += "- Ensure blog_short and article_full meet the specified word count targets\n"
    prompt += "- Episode notes should be well-structured with clear topics, takeaways, and timestamps\n"
    prompt += "- Extract meaningful timestamps from the transcript content\n"
    prompt += "- Make content engaging, informative, and true to the transcript\n"
    
    return prompt


def get_blog_writeups_system_message() -> str:
    """Get the system message for blog writeups generation."""
    return """You are an expert content writer specializing in converting podcast transcripts into engaging blog articles, comprehensive articles, and structured episode notes.

Your expertise includes:
- Creating engaging, SEO-friendly blog posts and articles
- Adapting content tone (personal, formal, casual) and perspective (first/third person)
- Structuring content with clear topics, takeaways, and timestamps
- Meeting specific word count requirements while maintaining quality
- Extracting key insights and actionable information from transcripts

Always return valid JSON only, no markdown formatting, no code blocks."""

