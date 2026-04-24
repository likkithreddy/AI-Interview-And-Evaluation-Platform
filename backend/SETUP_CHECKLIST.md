# Day 3 Quick Setup Checklist

## Pre-Deployment

- [ ] Have Google Gemini API key (get from https://aistudio.google.com/app/apikeys)
- [ ] Python 3.8+ installed
- [ ] pip/pip3 available
- [ ] Backend directory: `e:\AI_INTERVIEW\backend`

## Step 1: Install Dependencies

```bash
cd e:\AI_INTERVIEW\backend
pip install -r requirements.txt
```

Expected output should include:
```
Successfully installed ... google-genai-0.3.0 ...
```

## Step 2: Configure API Key

**Option A: Using .env file (Recommended)**
```bash
# Create file: e:\AI_INTERVIEW\backend\.env
# Add this line:
GEMINI_API_KEY=paste_your_api_key_here
```

**Option B: Using Environment Variable**
```powershell
# Windows PowerShell
$env:GEMINI_API_KEY="paste_your_api_key_here"
```

**Option C: Using .env.template**
```bash
# Copy .env.template to .env
cp .env.template .env

# Edit .env with your API key
# Replace: your_api_key_here
```

## Step 3: Verify Installation

```bash
# Check if dependencies are installed
pip list | findstr google-genai

# Should show:
# google-genai                          0.3.0
```

## Step 4: Start Backend Server

```bash
cd e:\AI_INTERVIEW\backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Expected Startup Output
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
INFO:     ✓ Gemini API key configured successfully
  or
WARNING:  ⚠️  GEMINI_API_KEY not configured. LLM features will use fallback responses.
```

## Step 5: Health Check

```bash
# In another terminal, run:
curl http://localhost:8000/health

# Should return:
# {
#   "status": "ok",
#   "message": "AI Interview Platform is running",
#   "version": "Day 3 with Gemini",
#   "gemini": "configured"
# }
```

## Step 6: Quick Interview Flow Test

### 6a. Start Interview
```bash
curl -X POST http://localhost:8000/interview/start/role \
  -H "Content-Type: application/json" \
  -d '{"role": "Junior Developer", "mode": "text"}'
```

**Save the `session_id` from response**

### 6b. Submit Answer
```bash
curl -X POST http://localhost:8000/interview/answer \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "PASTE_SESSION_ID_HERE",
    "answer": "I am interested in this role because I enjoy writing clean code and solving problems."
  }'
```

**Verify response includes evaluation object:**
```json
{
  "evaluation": {
    "correctness": 2,
    "completeness": 2,
    "technical_depth": 2,
    "clarity": 3,
    "total_score": 9,
    ...
  }
}
```

### 6c. Repeat 5 More Times
Submit 5 more answers to complete the interview.

### 6d. Get Report
```bash
curl -X GET http://localhost:8000/interview/report/SESSION_ID
```

**Should return:**
```json
{
  "total_score": 54,
  "average_score": 9.0,
  "max_possible_score": 72,
  "readiness_label": "Developing",
  "strengths": [...],
  "weaknesses": [...],
  "recommendations": [...]
}
```

## Troubleshooting

### Issue: "GEMINI_API_KEY not configured"
**Solution:**
1. Check `.env` file exists in backend directory
2. Verify API key is pasted correctly (no extra spaces)
3. Restart the server after adding .env file
4. If using env variable, verify it's set in same terminal session

### Issue: "ModuleNotFoundError: No module named 'google'"
**Solution:**
```bash
pip install google-genai==0.3.0
```

### Issue: Long wait time (>5 seconds) on answer submission
**Solution:**
- Normal for Gemini API (~500-1000ms per answer)
- Verify network connection
- Check API key is valid at https://aistudio.google.com/app/apikeys
- Check if API has daily quota limits enabled

### Issue: Evaluation always shows default scores (2,2,2,2)
**Solution:**
1. Verify API key is correct
2. Check Google Cloud billing is enabled
3. Look at server logs for "Error evaluating answer"
4. API key may have been deactivated

### Issue: JSON parsing errors in logs
**Solution:**
- This is expected fallback behavior
- System will use default evaluation
- In production, may need to improve prompt engineering
- Add more specific JSON formatting instructions to prompt

## File Structure Verification

Verify these files exist:
```
backend/
├── app/
│   ├── models/
│   │   └── schemas.py (updated with EvaluationData, InterviewReport)
│   ├── services/
│   │   ├── llm_service.py (NEW - Gemini integration)
│   │   ├── evaluator.py (NEW - Evaluation logic)
│   │   ├── interview_manager.py (updated)
│   │   ├── question_generator.py (updated docstring)
│   │   └── resume_parser.py (unchanged)
│   ├── routes/
│   │   └── interview.py (updated with /report endpoint)
│   ├── core/
│   │   └── session_store.py (unchanged)
│   └── main.py (updated)
├── requirements.txt (updated with google-genai)
├── .env.template (NEW)
├── .env (CREATE THIS)
├── DAY3_UPGRADE.md (NEW - documentation)
└── API_EXAMPLES.md (NEW - examples)
```

## Performance Baseline

After setup, verify these response times:
- Health check: <50ms
- Start interview: <100ms
- Submit answer (with evaluation): 500-1500ms
- Get report: <100ms

Slower times indicate network/API delays are normal.

## Backend Ready Indicators

✅ All these should be true:
- [ ] Server starts without errors
- [ ] Health check returns "ok"
- [ ] Gemini status shows "configured" or acceptable fallback
- [ ] First answer returns evaluation object
- [ ] Evaluation has all required fields (correctness, completeness, etc.)
- [ ] Report endpoint returns valid InterviewReport
- [ ] Readiness label is one of: "Beginner", "Developing", "Job Ready"

## Frontend Integration Next Steps

1. Update `/interview/report` page to call new endpoint:
   ```javascript
   const report = await fetch(`/interview/report/${sessionId}`).then(r => r.json());
   ```

2. Display new report fields:
   - `total_score` / `max_possible_score`
   - `readiness_label` (with color badge)
   - `recommendations` (as list)
   - `strengths` and `weaknesses` (as lists)

3. In transcript view, show evaluation details for each Q&A:
   ```javascript
   item.evaluation && (
     <EvaluationCard evaluation={item.evaluation} />
   )
   ```

4. Test end-to-end with frontend at `localhost:3000`

## Cleanup / Reset

To start fresh:
```bash
# Stop the server (Ctrl+C)

# Clear session cache (server restart will do this)
# (In-memory, so clearing happens on server restart)

# To restart:
uvicorn app.main:app --reload
```

## Support Resources

- Gemini API: https://ai.google.dev/
- Google GenAI Python SDK: https://github.com/googleapis/python-genai
- API Key Management: https://aistudio.google.com/app/apikeys
- FastAPI Docs: http://localhost:8000/docs (when server is running)

## Next: Day 4+ Features

After Day 3 stabilizes, consider:
- [ ] Database persistence (replace in-memory session storage)
- [ ] User authentication and account system
- [ ] Interview history and analytics
- [ ] Custom evaluation rubrics
- [ ] Parallel interview scheduling
- [ ] Export reports as PDF/CSV
- [ ] Real-time scoring dashboard
- [ ] Interview recording (audio/video)
