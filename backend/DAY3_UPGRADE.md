# Day 3 Upgrade Guide: Gemini AI Evaluation

## Overview
Day 3 upgrades your AI Interview Platform with Gemini API integration for intelligent answer evaluation and comprehensive interview reports.

## What's New

### 1. Gemini-Based Answer Evaluation
Every answer submitted by the candidate is now evaluated by Gemini API on four dimensions:
- **Correctness** (0-3): Technical accuracy
- **Completeness** (0-3): Addresses all question aspects
- **Technical Depth** (0-3): Depth of understanding shown
- **Clarity** (0-3): Communication clarity

### 2. Rich Evaluation Feedback
Each answer now includes:
- **Total Score**: Sum of all dimensions (0-12)
- **Feedback**: Brief specific feedback on the answer
- **Strengths**: List of demonstrated strengths
- **Weaknesses**: Areas for improvement
- **Follow-up Needed**: Boolean indicating if follow-up is recommended

### 3. Final Interview Report
New `/interview/report/{session_id}` endpoint returns:
- **Total Score**: Sum of all question scores
- **Average Score**: Average per question
- **Overall Strengths**: Top strengths across all answers
- **Overall Weaknesses**: Top areas for improvement
- **Recommendations**: Personalized recommendations
- **Readiness Label**: "Beginner" | "Developing" | "Job Ready"

### 4. Enhanced Transcript
Each transcript item now stores:
```json
{
  "question": "string",
  "answer": "string",
  "evaluation": {
    "correctness": 0-3,
    "completeness": 0-3,
    "technical_depth": 0-3,
    "clarity": 0-3,
    "total_score": 0-12,
    "feedback": "string",
    "strengths": ["string"],
    "weaknesses": ["string"],
    "follow_up_needed": false
  }
}
```

## Installation & Setup

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

This installs:
- `google-genai==0.3.0` - Official Google GenAI SDK

### 2. Get Gemini API Key
1. Visit: https://aistudio.google.com/app/apikeys
2. Click "Get API key" and create a new key
3. Copy your API key

### 3. Configure Environment
**Option A: Using .env file**
```bash
# Create .env in backend/ directory
echo "GEMINI_API_KEY=your_key_here" > .env
```

**Option B: Set environment variable**
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="your_key_here"

# macOS/Linux bash
export GEMINI_API_KEY="your_key_here"
```

### 4. Start the Server
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Check startup message for Gemini configuration status.

## API Endpoints

### Existing Endpoints (Unchanged)
All Day 2 endpoints work as before:
- `POST /interview/start/role` - Start role interview
- `POST /interview/start/resume` - Start resume interview  
- `POST /interview/answer` - Submit answer (now includes evaluation)
- `POST /interview/end` - End interview

### New Endpoint (Day 3)
- `GET /interview/report/{session_id}` - Get final report

## Usage Example

```javascript
// 1. Start interview
const sessionResponse = await fetch('/interview/start/role', {
  method: 'POST',
  body: JSON.stringify({ role: 'Senior Engineer', mode: 'text' })
});
const { session } = await sessionResponse.json();

// 2. Submit answer (now evaluated by Gemini)
const answerResponse = await fetch('/interview/answer', {
  method: 'POST',
  body: JSON.stringify({
    session_id: session.session_id,
    answer: "I'm interested because..."
  })
});
const updated = await answerResponse.json();

// 3. Each transcript item now has evaluation
console.log(updated.session.transcript[0].evaluation);
// {
//   "correctness": 3,
//   "completeness": 2,
//   "technical_depth": 2,
//   "clarity": 3,
//   "total_score": 10,
//   "feedback": "Clear articulation of interest..."
//   ...
// }

// 4. Get final report after interview ends
const reportResponse = await fetch(
  `/interview/report/${session.session_id}`
);
const report = await reportResponse.json();

console.log(report);
// {
//   "total_score": 58,
//   "average_score": 9.67,
//   "max_possible_score": 72,
//   "readiness_label": "Job Ready",
//   "strengths": ["Clear communication", "Technical depth", ...],
//   "recommendations": ["Practice more advanced topics", ...]
// }
```

## Architecture

### New Files Created
1. **`app/services/llm_service.py`** - Gemini client & API integration
2. **`app/services/evaluator.py`** - Evaluation logic & report generation

### Updated Files
1. **`app/models/schemas.py`** - Added `EvaluationData` and `InterviewReport` models
2. **`app/services/interview_manager.py`** - Integrated evaluation into answer submission
3. **`app/routes/interview.py`** - Added `/report/{session_id}` endpoint
4. **`app/main.py`** - Added startup health checks for Gemini
5. **`requirements.txt`** - Added `google-genai==0.3.0`

### Data Flow
```
User Answer
    ↓
interview_manager.submit_answer()
    ↓
evaluator.evaluate_answer_response()
    ↓
llm_service.evaluate_answer()
    ↓ (calls Gemini API)
Evaluation Result (with fallback if API fails)
    ↓
Store in transcript with question & answer
    ↓
Return to frontend
```

## Error Handling & Fallbacks

The system is designed to be resilient:

### If Gemini API Fails
- Returns safe default evaluation (all scores set to 2)
- Interview continues normally
- System is not blocking (won't crash on API errors)
- Log warnings for debugging

### If API Key Not Set
- System starts normally with warning: "GEMINI_API_KEY not configured"
- Uses fallback evaluations for all answers
- Front-end doesn't know the difference

## Architecture Principles

### 1. Separation of Concerns
- `llm_service.py`: Handles Gemini API calls only
- `evaluator.py`: Handles evaluation logic & report generation
- `interview_manager.py`: Manages interview workflow
- `question_generator.py`: Controls interview flow (deterministic, rule-based)

### 2. Deterministic Flow Control
- Question generation remains **rule-based and deterministic**
- Stage transitions based on `questions_asked` counter
- Max questions enforced at interview_manager level
- Gemini used ONLY for evaluation, not flow control

### 3. Modular & Extensible
- LLM service can be swapped out for other providers
- Evaluation logic encapsulated in evaluator service
- Error handling with meaningful fallbacks

## Frontend Updates Needed

The frontend interview report page should now:

1. Call `/interview/report/{session_id}` instead of computing scores
2. Display the new `InterviewReport` fields:
   - `total_score` / `max_possible_score`
   - `readiness_label`
   - `recommendations`

3. In transcript view, show evaluation details:
   ```javascript
   transcript.map(item => (
     <div>
       <p><strong>Q:</strong> {item.question}</p>
       <p><strong>A:</strong> {item.answer}</p>
       {item.evaluation && (
         <div className="evaluation">
           <p>Score: {item.evaluation.total_score}/12</p>
           <p>Feedback: {item.evaluation.feedback}</p>
           <p>Strengths: {item.evaluation.strengths.join(', ')}</p>
           <p>Weaknesses: {item.evaluation.weaknesses.join(', ')}</p>
         </div>
       )}
     </div>
   ))
   ```

## Testing

### Quick Manual Test
```bash
# 1. Set API key
$env:GEMINI_API_KEY="your_key"

# 2. Start backend
uvicorn app.main:app --reload

# 3. In another terminal, test endpoint
curl http://localhost:8000/health

# 4. Should see Gemini status in response
```

### Full Interview Flow Test
1. Start role interview: `POST /interview/start/role`
2. Submit answer: `POST /interview/answer`
3. Check transcript has evaluation object
4. After 6 answers, get report: `GET /interview/report/{session_id}`

## Troubleshooting

### "GEMINI_API_KEY not configured"
- Check `.env` file exists with key
- Or set environment variable before running
- Restart the server

### Evaluation takes too long
- Gemini API calls add ~500-1000ms per answer
- This is normal - consider front-end timeout of 5-10 seconds
- System has fallback if timeout occurs

### Scores always default (2,2,2,2)
- Check API key validity: https://aistudio.google.com/app/apikeys
- Check server logs for Gemini error messages
- May need to enable billing on Google Cloud

### JSON parsing errors
- Check Gemini response structure
- Logs will show exact error
- System will use fallback evaluation

## Performance Notes

- Gemini API: ~500ms-1s per answer evaluation
- Interview with 6 answers: ~3-6 seconds additional latency
- Recommend showing loading state in front-end during answer submission
- Report generation: <100ms (just aggregation of existing data)

## Future Enhancements

1. **Follow-up Question Generation** - Use `follow_up_needed` flag to trigger Gemini-generated follow-ups
2. **Database Persistence** - Store sessions and evaluations in database
3. **Comparative Analytics** - Track candidate performance over multiple interviews
4. **Streaming Evaluation** - Real-time evaluation feedback
5. **Custom Rubrics** - Allow users to define custom evaluation criteria

## Support

For issues with Gemini SDK:
- Official Docs: https://ai.google.dev/
- API Reference: https://ai.google.dev/docs
- Python SDK: https://github.com/googleapis/python-genai

For issues with this platform:
- Check logs in server terminal
- Verify `.env` file has correct API key
- Test API key at: https://aistudio.google.com/app/apikeys
