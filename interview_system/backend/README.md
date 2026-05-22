# Interview Assistant Backend

## What this adds

This module turns the existing interview data into a minimal usable interview assistant with:

- metadata filtering over `role / type / topic / difficulty`
- keyword, vector, and hybrid retrieval
- session memory with SQLite persistence
- rule-based answer evaluation
- follow-up generation
- end-of-session summary

## API routes

The new routes are mounted under `/api/interview-assistant/*`.

This avoids breaking the existing legacy `/api/interview/*` contract that is already used elsewhere in the project.

## Start the backend

From the repo root:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\dev-backend.ps1
```

Or run uvicorn directly:

```powershell
.\backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 0.0.0.0 --port 8010 --reload --reload-dir backend --reload-dir interview_system
```

## Minimal demo flow

1. Start a session:

```bash
curl -X POST http://localhost:8010/api/interview-assistant/start ^
  -H "Content-Type: application/json" ^
  -d "{\"role\":\"java\",\"preferred_types\":[\"technical\",\"scenario\"],\"preferred_topics\":[\"redis\"],\"difficulty_strategy\":\"adaptive\"}"
```

2. Submit an answer:

```bash
curl -X POST http://localhost:8010/api/interview-assistant/answer ^
  -H "Content-Type: application/json" ^
  -d "{\"session_id\":\"<session_id>\",\"answer\":\"HashMap 在线程并发写入时可能出现数据覆盖和链表结构异常。\"}"
```

3. Ask the next question:

```bash
curl -X POST http://localhost:8010/api/interview-assistant/next ^
  -H "Content-Type: application/json" ^
  -d "{\"session_id\":\"<session_id>\"}"
```

4. Inspect session memory and history:

```bash
curl http://localhost:8010/api/interview-assistant/history/<session_id>
```

5. End the session:

```bash
curl -X POST http://localhost:8010/api/interview-assistant/end ^
  -H "Content-Type: application/json" ^
  -d "{\"session_id\":\"<session_id>\"}"
```
