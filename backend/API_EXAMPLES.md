# Day 3 API Usage Examples

## Complete Interview Flow Example

### 1. Start a Role-Based Interview
```bash
curl -X POST http://localhost:8000/interview/start/role \
  -H "Content-Type: application/json" \
  -d '{
    "role": "Senior Software Engineer",
    "mode": "text"
  }'
```

**Response:**
```json
{
  "session": {
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "interview_type": "role",
    "role": "Senior Software Engineer",
    "mode": "text",
    "current_question": "Tell me, why are you interested in the Senior Software Engineer position?",
    "current_stage": "intro",
    "questions_asked": 1,
    "max_questions": 6,
    "transcript": [],
    "topics_covered": ["introduction"],
    "status": "in_progress",
    "is_finished": false
  }
}
```

### 2. Submit First Answer (with Gemini Evaluation)
```bash
curl -X POST http://localhost:8000/interview/answer \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "answer": "I am very interested because I love solving complex technical problems and working with a talented team. I have experience in distributed systems and cloud infrastructure which aligns well with the role."
  }'
```

**Response:**
```json
{
  "session": {
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "questions_asked": 2,
    "current_question": "Can you tell me about your experience with the tech stack we use?",
    "current_stage": "role_technical",
    "transcript": [
      {
        "question": "Tell me, why are you interested in the Senior Software Engineer position?",
        "answer": "I am very interested because I love solving complex technical problems...",
        "evaluation": {
          "correctness": 3,
          "completeness": 3,
          "technical_depth": 2,
          "clarity": 3,
          "total_score": 11,
          "feedback": "Clear and articulate response showing enthusiasm and relevant experience alignment.",
          "strengths": ["Clear articulation", "Shows enthusiasm", "Demonstrates relevant experience"],
          "weaknesses": ["Could add more specific project examples"],
          "follow_up_needed": false
        }
      }
    ],
    "status": "in_progress",
    "is_finished": false
  }
}
```

### 3. Continue Interview (Answers 2-6)

Submit answers similarly for remaining questions. Each answer gets evaluated and stored with evaluation data.

### 4. Get Final Interview Report
After all 6 questions are answered:

```bash
curl -X GET http://localhost:8000/interview/report/550e8400-e29b-41d4-a716-446655440000
```

**Response:**
```json
{
  "total_score": 65,
  "average_score": 10.83,
  "max_possible_score": 72,
  "strengths": [
    "Strong technical knowledge",
    "Clear communication",
    "Problem-solving approach",
    "Experience with relevant stack",
    "Leadership mindset"
  ],
  "weaknesses": [
    "Limited experience with specific framework",
    "Could provide more specific examples",
    "Some gaps in containerization knowledge"
  ],
  "recommendations": [
    "Study more advanced deployment patterns",
    "Practice system design interviews",
    "Get hands-on experience with Kubernetes"
  ],
  "readiness_label": "Job Ready",
  "questions_asked": 6
}
```

---

## Resume-Based Interview Example

### 1. Start Resume-Based Interview
```bash
curl -X POST http://localhost:8000/interview/start/resume \
  -F "resume_file=@/path/to/resume.pdf" \
  -F "resume_summary=5 years of full-stack development experience with AWS and React" \
  -F "mode=text"
```

**Response:**
```json
{
  "session": {
    "session_id": "650e8400-e29b-41d4-a716-446655440001",
    "interview_type": "resume",
    "resume_filename": "resume.pdf",
    "resume_summary": "5 years of full-stack development experience with AWS and React",
    "extracted_text": "... extracted resume content ...",
    "current_question": "Please walk me through your most significant project and your role in it.",
    "current_stage": "intro",
    "questions_asked": 1,
    "max_questions": 6,
    "transcript": [],
    "status": "in_progress",
    "is_finished": false
  }
}
```

### 2-6. Submit Answers (Same as Role Interview)
Each answer is evaluated with Gemini across all dimensions.

### 7. Get Report
Same as role-based interview.

---

## Error Handling Examples

### API Key Not Configured
```bash
# Start the server without GEMINI_API_KEY set
# or with an invalid key
```

**Server logs will show:**
```
WARNING - GEMINI_API_KEY not set in environment variables
```

**Answer evaluation will still work** - uses safe default:
```json
{
  "correctness": 2,
  "completeness": 2,
  "technical_depth": 2,
  "clarity": 2,
  "total_score": 8,
  "feedback": "Answer recorded and stored for review.",
  "strengths": ["Clear communication"],
  "weaknesses": [],
  "follow_up_needed": false
}
```

### Session Not Found
```bash
curl http://localhost:8000/interview/report/invalid-session-id
```

**Response:**
```json
{
  "detail": "Session not found"
}
```

HTTP Status: 404

---

## Advanced Examples

### Get Health Status with Gemini Info
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "ok",
  "message": "AI Interview Platform is running",
  "version": "Day 3 with Gemini",
  "gemini": "configured"
}
```

### Single Transcript Entry Structure

Each transcript item has this structure:
```json
{
  "question": "What is your experience with microservices?",
  "answer": "I have built several microservices-based systems...",
  "evaluation": {
    "correctness": 3,
    "completeness": 2,
    "technical_depth": 3,
    "clarity": 2,
    "total_score": 10,
    "feedback": "Good understanding of microservices patterns with practical examples.",
    "strengths": [
      "Demonstrates practical experience",
      "Can explain trade-offs",
      "Knowledge of monitoring"
    ],
    "weaknesses": [
      "Could discuss testing strategies more",
      "Limited mention of security concerns"
    ],
    "follow_up_needed": true
  }
}
```

---

## Timing Considerations

### Response Times
- Start Interview: ~100ms (just session creation)
- Submit Answer: ~1-1.5s (includes Gemini API call)
  - Question generation: ~50ms
  - Gemini evaluation: ~500-1000ms
  - Session update: ~50ms
- Get Report: ~50-100ms (just aggregation)

### Recommended Timeouts
- Frontend: 5-10 seconds for answer submission
- Frontend: 2 seconds for other requests

---

## Testing Checklist

- [ ] Set GEMINI_API_KEY environment variable
- [ ] Start backend: `uvicorn app.main:app --reload`
- [ ] Check health: `curl http://localhost:8000/health`
- [ ] Start role interview
- [ ] Submit 3-4 answers and verify evaluation data
- [ ] Submit remaining answers
- [ ] Get final report
- [ ] Verify readiness_label is "Beginner", "Developing", or "Job Ready"
- [ ] Verify total_score = sum of all transcript total_scores
- [ ] Verify average_score = total_score / questions_asked

---

## Frontend Integration Checklist

Frontend should be updated to:
- [ ] Show loading indicator during answer submission (takes ~1-1.5s)
- [ ] Display evaluation data in real-time after each answer
- [ ] Show the new report page with:
  - [ ] Progress showing total_score / max_possible_score
  - [ ] Readiness badge (color-coded)
  - [ ] Strengths list
  - [ ] Weaknesses list
  - [ ] Actionable recommendations
  - [ ] Transcript with evaluation details in collapsible sections

---

## Debugging Tips

### Check if Gemini is Working
```bash
# Look for this in server logs after submitting an answer
grep "Answer evaluated successfully" logs.txt
```

### Check Gemini Errors
```bash
# Look for warnings/errors
grep "Error evaluating answer" logs.txt
grep "GEMINI" logs.txt
```

### Verify API Key
```bash
# Check if API key is valid at:
https://aistudio.google.com/app/apikeys

# Or test with curl:
curl -H "x-goog-api-key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents": [{"parts": [{"text": "Hello"}]}]}' \
  https://generativelanguage.googleapis.com/v1beta/models/gemini-2-flash:generateContent
```

### View Complete Session with Evaluations
```bash
# Use Python to pretty-print the session data
python -c "
import json
import requests
response = requests.get('http://localhost:8000/interview/report/SESSION_ID')
print(json.dumps(response.json(), indent=2))
"
```
