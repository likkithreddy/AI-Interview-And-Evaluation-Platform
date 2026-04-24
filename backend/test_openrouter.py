#!/usr/bin/env python
"""Test OpenRouter service"""

import sys
sys.path.insert(0, '.')

print("Testing OpenRouter service...")
print("=" * 60)

try:
    from app.services.question_llm_service import get_groq_question_service
    print("✓ OpenRouter service imported successfully")
except Exception as e:
    print(f"✗ Failed to import: {e}")
    sys.exit(1)

try:
    service = get_groq_question_service()
    print("✓ OpenRouter service instantiated")
except Exception as e:
    print(f"✗ Failed to instantiate: {e}")
    sys.exit(1)

try:
    result = service.generate_question(
        interview_type='role', 
        current_stage='intro', 
        role='Software Engineer'
    )
    print("✓ Question generation called successfully")
    print(f"Response type: {type(result)}")
    print(f"Question: {result.get('question', 'N/A')[:100]}")
    print(f"Question type: {result.get('question_type', 'N/A')}")
except Exception as e:
    print(f"✗ Generation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✓ OpenRouter service is working!")
print("\nNext steps:")
print("1. Get an OpenRouter API key from https://openrouter.ai/keys")
print("2. Update OPENROUTER_API_KEY in .env file")
print("3. Run the app to start using OpenRouter for questions")
