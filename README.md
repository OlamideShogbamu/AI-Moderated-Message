# AI Chat with Moderation (Gemini API)

A Python implementation of AI text generation using Google's Gemini API with built-in input/output moderation to filter harmful content.

## 📋 Features

- **✅ Input Moderation**: Blocks prompts containing banned keywords before sending to AI
- **✅ Output Moderation**: Redacts or blocks AI responses containing harmful content
- **✅ System Prompt**: Guides AI behavior for safe, helpful responses
- **✅ Multiple Interfaces**: Command-line script and Flask REST API
- **✅ Configurable**: Easy to extend banned keywords list

## 🛡️ Moderation System

### Banned Keywords

The system blocks the following categories:
- Violence: kill, murder, bomb, weapon
- Cybersecurity threats: hack, exploit, malware, virus
- Self-harm: suicide, self-harm, overdose
- Illegal substances: drugs, cocaine, meth
- Hate speech: racist, terrorism, attack

### Moderation Behavior

**Input Moderation:**
- If input contains banned keywords → Request is blocked
- User receives: `"Your input violated the moderation policy"`

**Output Moderation:**
- Banned keywords in AI response → Replaced with `[REDACTED]`
- If >3 redactions → Response is blocked entirely