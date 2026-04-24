#!/usr/bin/env python
"""Test Groq service"""

import sys
sys.path.insert(0, '.')

from app.services.question_llm_service import get_groq_question_service

print("Testing Groq service...")
service = get_groq_question_service()
result = service.generate_question(
    interview_type='role', 
    current_stage='intro', 
    role='Software Engineer'
)

print(f"✓ Groq service initialized")
print(f"Response type: {type(result)}")
print(f"Question generated: {result.get('question', 'N/A')[:100]}")
print(f"Question type: {result.get('question_type', 'N/A')}")
