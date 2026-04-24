#!/usr/bin/env python
"""
Comprehensive test script to verify the hybrid Groq+Gemini backend.
Tests all critical flows including fallback scenarios.
"""

import os
import sys
import logging
from pathlib import Path

# Set up path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_imports():
    """Test that all imports work correctly"""
    logger.info("=" * 60)
    logger.info("TEST 1: Testing imports")
    logger.info("=" * 60)
    
    try:
        from app.services.evaluation_llm_service import get_gemini_evaluation_service
        logger.info("✓ Gemini evaluation service imports")
    except Exception as e:
        logger.error(f"✗ Gemini evaluation service import failed: {e}")
        return False
    
    try:
        from app.services.question_llm_service import get_groq_question_service
        logger.info("✓ Groq question service imports")
    except Exception as e:
        logger.error(f"✗ Groq question service import failed: {e}")
        return False
    
    try:
        from app.services.question_generator import QuestionGenerator
        logger.info("✓ Question generator imports")
    except Exception as e:
        logger.error(f"✗ Question generator import failed: {e}")
        return False
    
    try:
        from app.services.evaluator import EvaluatorService
        logger.info("✓ Evaluator service imports")
    except Exception as e:
        logger.error(f"✗ Evaluator service import failed: {e}")
        return False
    
    try:
        from app.services.interview_manager import InterviewManager
        logger.info("✓ Interview manager imports")
    except Exception as e:
        logger.error(f"✗ Interview manager import failed: {e}")
        return False
    
    return True


def test_api_keys():
    """Test API key loading from environment"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: Testing API key loading")
    logger.info("=" * 60)
    
    gemini_key = os.getenv("GEMINI_API_KEY")
    groq_key = os.getenv("GROQ_API_KEY")
    
    if gemini_key:
        logger.info(f"✓ GEMINI_API_KEY found (length: {len(gemini_key)})")
    else:
        logger.warning("⚠️  GEMINI_API_KEY not found - will use fallback")
    
    if groq_key:
        logger.info(f"✓ GROQ_API_KEY found (length: {len(groq_key)})")
    else:
        logger.warning("⚠️  GROQ_API_KEY not found - will use fallback")
    
    return True


def test_evaluation_service():
    """Test evaluation service without API (fallback mode)"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 3: Testing evaluation service (fallback mode)")
    logger.info("=" * 60)
    
    try:
        from app.services.evaluation_llm_service import get_gemini_evaluation_service
        
        # Temporarily clear API key to test fallback
        original_key = os.getenv("GEMINI_API_KEY")
        if "GEMINI_API_KEY" in os.environ:
            del os.environ["GEMINI_API_KEY"]
        
        eval_service = get_gemini_evaluation_service()
        result = eval_service.evaluate_answer(
            question="What is Python?",
            answer="Python is a programming language used for development.",
            interview_type="role",
            context="Software Engineer role"
        )
        
        if result and "total_score" in result:
            logger.info(f"✓ Evaluation fallback works: Score = {result['total_score']}/12")
            logger.info(f"  Feedback: {result['feedback']}")
        else:
            logger.error("✗ Evaluation fallback returned invalid response")
            return False
        
        # Restore key
        if original_key:
            os.environ["GEMINI_API_KEY"] = original_key
        
        return True
    except Exception as e:
        logger.error(f"✗ Evaluation service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_question_generator():
    """Test question generator without API (fallback mode)"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 4: Testing question generator (fallback mode)")
    logger.info("=" * 60)
    
    try:
        from app.services.question_generator import QuestionGenerator
        
        # Temporarily clear API key to test fallback
        original_key = os.getenv("GROQ_API_KEY")
        if "GROQ_API_KEY" in os.environ:
            del os.environ["GROQ_API_KEY"]
        
        # Test intro question
        intro_q, stage, qtype = QuestionGenerator.get_intro_question(
            interview_type="role",
            role="Software Engineer",
            extracted_text=None,
            resume_summary=None
        )
        
        if intro_q and stage == "intro":
            logger.info(f"✓ Intro question generated: {intro_q}")
        else:
            logger.error("✗ Intro question generation failed")
            return False
        
        # Test next question
        next_q, next_stage, next_qtype = QuestionGenerator.get_next_question(
            interview_type="role",
            questions_asked=1,
            role="Software Engineer",
            extracted_text=None,
            resume_summary=None,
            previous_question=intro_q,
            previous_answer="I'm interested because...",
            topics_covered=["introduction"]
        )
        
        if next_q and next_stage:
            logger.info(f"✓ Next question generated: {next_q}")
            logger.info(f"  Stage: {next_stage}")
        else:
            logger.error("✗ Next question generation failed")
            return False
        
        # Restore key
        if original_key:
            os.environ["GROQ_API_KEY"] = original_key
        
        return True
    except Exception as e:
        logger.error(f"✗ Question generator test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_interview_flow():
    """Test complete interview flow without APIs"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 5: Testing interview flow (fallback mode)")
    logger.info("=" * 60)
    
    try:
        from app.services.interview_manager import InterviewManager
        from app.core.session_store import session_store
        
        # Clear API keys to test fallback
        original_gemini = os.getenv("GEMINI_API_KEY")
        original_groq = os.getenv("GROQ_API_KEY")
        if "GEMINI_API_KEY" in os.environ:
            del os.environ["GEMINI_API_KEY"]
        if "GROQ_API_KEY" in os.environ:
            del os.environ["GROQ_API_KEY"]
        
        manager = InterviewManager(store=session_store)
        
        # Start role interview
        session = manager.start_role_interview(role="Software Engineer", mode="text")
        logger.info(f"✓ Interview started: {session.session_id}")
        logger.info(f"  First question: {session.current_question[:80]}...")
        
        # Submit answer
        session = manager.submit_answer(
            session_id=session.session_id,
            answer="I have 5 years of Python experience and have built several projects with Django and FastAPI."
        )
        logger.info(f"✓ Answer submitted")
        logger.info(f"  Current score: {len(session.transcript)} QA pairs")
        logger.info(f"  Next question: {session.current_question[:80]}...")
        
        # Submit multiple answers to test flow
        for i in range(2, 4):
            session = manager.submit_answer(
                session_id=session.session_id,
                answer=f"This is my answer number {i} to demonstrate flow."
            )
            logger.info(f"✓ Answer {i} submitted (Questions: {session.questions_asked}/{session.max_questions})")
        
        # Check interview status
        if session.status in ["in_progress", "completed"]:
            logger.info(f"✓ Interview status valid: {session.status}")
        else:
            logger.error(f"✗ Invalid interview status: {session.status}")
            return False
        
        # Restore keys
        if original_gemini:
            os.environ["GEMINI_API_KEY"] = original_gemini
        if original_groq:
            os.environ["GROQ_API_KEY"] = original_groq
        
        return True
    except Exception as e:
        logger.error(f"✗ Interview flow test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_report_generation():
    """Test report generation"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 6: Testing report generation")
    logger.info("=" * 60)
    
    try:
        from app.services.evaluator import EvaluatorService
        
        evaluator = EvaluatorService()
        
        # Create mock transcript
        transcript = [
            {
                "question": "Tell me about yourself",
                "answer": "I'm a software engineer with 5 years of experience",
                "evaluation": {
                    "correctness": 3,
                    "completeness": 2,
                    "technical_depth": 2,
                    "clarity": 3,
                    "total_score": 10,
                    "feedback": "Good introduction",
                    "strengths": ["Clear communication"],
                    "weaknesses": ["Could add more technical detail"],
                    "follow_up_needed": False
                }
            },
            {
                "question": "What's your experience with Python?",
                "answer": "I've used Python for 5 years in Django and FastAPI projects",
                "evaluation": {
                    "correctness": 3,
                    "completeness": 3,
                    "technical_depth": 2,
                    "clarity": 3,
                    "total_score": 11,
                    "feedback": "Good technical answer",
                    "strengths": ["Specific examples"],
                    "weaknesses": [],
                    "follow_up_needed": False
                }
            }
        ]
        
        report = evaluator.generate_interview_report(
            transcript=transcript,
            interview_type="role",
            questions_asked=2,
            max_questions=6
        )
        
        logger.info(f"✓ Report generated")
        logger.info(f"  Average score: {report.average_score}/12")
        logger.info(f"  Readiness: {report.readiness_label}")
        logger.info(f"  Strengths: {', '.join(report.strengths)}")
        logger.info(f"  Recommendations: {len(report.recommendations)} provided")
        
        return True
    except Exception as e:
        logger.error(f"✗ Report generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    logger.info("\n" + "=" * 60)
    logger.info("HYBRID LLM BACKEND VERIFICATION")
    logger.info("Testing Groq (questions) + Gemini (evaluation) backend")
    logger.info("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("API Keys", test_api_keys),
        ("Evaluation Service", test_evaluation_service),
        ("Question Generator", test_question_generator),
        ("Interview Flow", test_interview_flow),
        ("Report Generation", test_report_generation),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"✗ {name} test crashed: {e}")
            results.append((name, False))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {name}")
    
    logger.info(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! Backend is working correctly.")
        return 0
    else:
        logger.error("❌ Some tests failed. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
