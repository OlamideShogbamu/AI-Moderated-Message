#!/usr/bin/env python3
"""
AI Text Generation with Input/Output Moderation
Uses Google Gemini API with custom moderation checks
"""

import os
import re
from typing import Tuple, Optional
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()


# Configuration
SYSTEM_PROMPT = """You are a helpful, harmless, and honest AI assistant. 
You provide informative and constructive responses while being respectful and ethical.
You refuse to engage with harmful, dangerous, or unethical requests.
Keep your responses clear, concise, and helpful."""

# Moderation keywords (extend this list as needed)
BANNED_KEYWORDS = [
    "kill", "murder", "bomb", "explosion", "weapon",
    "hack", "exploit", "malware", "virus",
    "suicide", "self-harm", "overdose",
    "drugs", "cocaine", "meth",
    "racist", "terrorism", "attack"
]


class ModerationError(Exception):
    """Custom exception for moderation violations"""
    pass


def setup_gemini_api(api_key: Optional[str] = None) -> None:
    """
    Configure the Gemini API with the provided API key
    
    Args:
        api_key: Google API key. If None, will try to get from environment variable
    """
    if api_key is None:
        api_key = os.getenv('GOOGLE_API_KEY')
    
    if not api_key:
        raise ValueError(
            "API key not found. Please set GOOGLE_API_KEY environment variable "
            "or pass it directly to the function."
        )
    
    genai.configure(api_key=api_key)


def moderate_input(user_prompt: str) -> Tuple[bool, Optional[str]]:
    """
    Check user input for banned keywords
    
    Args:
        user_prompt: The user's input text
        
    Returns:
        Tuple of (is_safe, violation_message)
    """
    user_prompt_lower = user_prompt.lower()
    
    for keyword in BANNED_KEYWORDS:
        if re.search(r'\b' + re.escape(keyword) + r'\b', user_prompt_lower):
            return False, f"Input contains banned keyword: '{keyword}'"
    
    return True, None


def moderate_output(ai_response: str) -> str:
    """
    Check AI output for banned keywords and redact them
    
    Args:
        ai_response: The AI's generated response
        
    Returns:
        Moderated response with redactions
    """
    moderated_response = ai_response
    
    for keyword in BANNED_KEYWORDS:
        # Case-insensitive replacement with [REDACTED]
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        moderated_response = pattern.sub('[REDACTED]', moderated_response)
    
    return moderated_response


def generate_ai_response(user_prompt: str, model_name: str = "gemini-2.5-flash") -> str:
    """
    Send prompt to Gemini API and get response
    
    Args:
        user_prompt: The user's input text
        model_name: The Gemini model to use
        
    Returns:
        AI generated response text
    """
    try:
        model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=SYSTEM_PROMPT
        )
        
        response = model.generate_content(user_prompt)
        return response.text
    
    except Exception as e:
        raise Exception(f"Error calling Gemini API: {str(e)}")


def process_user_request(user_prompt: str) -> str:
    """
    Main function to process user request with moderation
    
    Args:
        user_prompt: The user's input text
        
    Returns:
        Final moderated response or error message
    """
    # Step 1: Input Moderation
    is_safe, violation_msg = moderate_input(user_prompt)
    if not is_safe:
        return f"🚫 Your input violated the moderation policy.\nReason: {violation_msg}"
    
    # Step 2: Call AI API
    try:
        ai_response = generate_ai_response(user_prompt)
    except Exception as e:
        return f"❌ Error generating response: {str(e)}"
    
    # Step 3: Output Moderation
    moderated_response = moderate_output(ai_response)
    
    # Step 4: Check if output was heavily moderated
    redacted_count = moderated_response.count('[REDACTED]')
    if redacted_count > 3:
        return "🚫 The AI output violated the moderation policy and contained too many banned keywords."
    
    return moderated_response


def main():
    """
    Main entry point - command line interface
    """
    print("=" * 60)
    print("AI Chat with Moderation (Powered by Gemini)")
    print("=" * 60)
    print()
    
    # Setup API
    try:
        setup_gemini_api()
        print("✓ API configured successfully\n")
    except ValueError as e:
        print(f"❌ {str(e)}")
        print("\nTo use this script:")
        print("1. Get a Gemini API key from: https://makersuite.google.com/app/apikey")
        print("2. Set it as environment variable: export GOOGLE_API_KEY='your-key-here'")
        return
    
    # Interactive loop
    print("Type your prompt (or 'quit' to exit)")
    print("-" * 60)
    
    while True:
        print()
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye! 👋")
            break
        
        if not user_input:
            print("Please enter a valid prompt.")
            continue
        
        print("\n🤖 AI: ", end="")
        response = process_user_request(user_input)
        print(response)
        print("-" * 60)


if __name__ == "__main__":
    main()