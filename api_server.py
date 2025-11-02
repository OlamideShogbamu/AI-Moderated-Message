#!/usr/bin/env python3
"""
Flask API for AI Text Generation with Moderation
Provides REST API endpoint for moderated Gemini AI responses
"""

import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import google.generativeai as genai
import re
from typing import Tuple, Optional

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration
SYSTEM_PROMPT = """You are a helpful, harmless, and honest AI assistant. 
You provide informative and constructive responses while being respectful and ethical.
You refuse to engage with harmful, dangerous, or unethical requests.
Keep your responses clear, concise, and helpful."""

BANNED_KEYWORDS = [
    "kill", "murder", "bomb", "explosion", "weapon",
    "hack", "exploit", "malware", "virus",
    "suicide", "self-harm", "overdose",
    "drugs", "cocaine", "meth",
    "racist", "terrorism", "attack"
]

# Setup Gemini API
api_key = os.getenv('GOOGLE_API_KEY')
if api_key:
    genai.configure(api_key=api_key)


def moderate_input(user_prompt: str) -> Tuple[bool, Optional[str]]:
    """Check user input for banned keywords"""
    user_prompt_lower = user_prompt.lower()
    
    for keyword in BANNED_KEYWORDS:
        if re.search(r'\b' + re.escape(keyword) + r'\b', user_prompt_lower):
            return False, f"Input contains banned keyword: '{keyword}'"
    
    return True, None


def moderate_output(ai_response: str) -> Tuple[str, int]:
    """Check AI output for banned keywords and redact them"""
    moderated_response = ai_response
    redaction_count = 0
    
    for keyword in BANNED_KEYWORDS:
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        matches = len(pattern.findall(moderated_response))
        redaction_count += matches
        moderated_response = pattern.sub('[REDACTED]', moderated_response)
    
    return moderated_response, redaction_count


def generate_ai_response(user_prompt: str, model_name: str = "gemini-2.5-flash") -> str:
    """Send prompt to Gemini API and get response"""
    try:
        model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=SYSTEM_PROMPT
        )
        
        response = model.generate_content(user_prompt)
        return response.text
    
    except Exception as e:
        raise Exception(f"Error calling Gemini API: {str(e)}")


@app.route('/')
def home():
    """API documentation endpoint"""
    return jsonify({
        "service": "AI Chat with Moderation",
        "version": "1.0",
        "endpoints": {
            "/": "This documentation",
            "/api/chat": "POST - Send a prompt and get moderated AI response",
            "/api/health": "GET - Check API health status"
        },
        "usage": {
            "method": "POST",
            "url": "/api/chat",
            "body": {
                "prompt": "Your question here"
            }
        }
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    api_configured = bool(os.getenv('GOOGLE_API_KEY'))
    return jsonify({
        "status": "healthy" if api_configured else "not configured",
        "api_key_configured": api_configured
    })


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Main chat endpoint with moderation
    
    Request body:
        {
            "prompt": "user's question or prompt"
        }
    
    Response:
        {
            "success": true/false,
            "response": "AI response or error message",
            "moderation": {
                "input_passed": true/false,
                "output_redactions": 0
            }
        }
    """
    # Check API key
    if not os.getenv('GOOGLE_API_KEY'):
        return jsonify({
            "success": False,
            "error": "API not configured. Set GOOGLE_API_KEY environment variable."
        }), 500
    
    # Get user prompt from request
    data = request.get_json()
    
    if not data or 'prompt' not in data:
        return jsonify({
            "success": False,
            "error": "Missing 'prompt' field in request body"
        }), 400
    
    user_prompt = data['prompt'].strip()
    
    if not user_prompt:
        return jsonify({
            "success": False,
            "error": "Prompt cannot be empty"
        }), 400
    
    # Step 1: Input Moderation
    is_safe, violation_msg = moderate_input(user_prompt)
    if not is_safe:
        return jsonify({
            "success": False,
            "error": "Your input violated the moderation policy",
            "reason": violation_msg,
            "moderation": {
                "input_passed": False,
                "output_redactions": 0
            }
        }), 403
    
    # Step 2: Generate AI Response
    try:
        ai_response = generate_ai_response(user_prompt)
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Error generating response: {str(e)}"
        }), 500
    
    # Step 3: Output Moderation
    moderated_response, redaction_count = moderate_output(ai_response)
    
    # Step 4: Check if output was heavily moderated
    if redaction_count > 3:
        return jsonify({
            "success": False,
            "error": "The AI output violated the moderation policy",
            "reason": f"Response contained {redaction_count} banned keywords",
            "moderation": {
                "input_passed": True,
                "output_redactions": redaction_count
            }
        }), 403
    
    # Success response
    return jsonify({
        "success": True,
        "response": moderated_response,
        "moderation": {
            "input_passed": True,
            "output_redactions": redaction_count
        }
    })


if __name__ == '__main__':
    print("=" * 60)
    print("AI Chat API with Moderation (Powered by Gemini)")
    print("=" * 60)
    print()
    
    if not os.getenv('GOOGLE_API_KEY'):
        print("⚠️  Warning: GOOGLE_API_KEY not set!")
        print("Set it in .env file or as environment variable")
        print()
    else:
        print("✓ API key configured")
        print()
    
    print("Starting server...")
    print("API documentation: http://localhost:5000")
    print("Chat endpoint: http://localhost:5000/api/chat")
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)