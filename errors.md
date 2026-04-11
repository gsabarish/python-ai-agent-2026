# Troubleshooting Log

## Bedrock Agent 424 Error — Model Timeout
**Symptom:** `failureCode: 424 — received model timeout/error exception from Bedrock`
**Cause:** Model ID missing the `us.` cross-region inference prefix
**Fix:** Change model ID from `amazon.nova-pro-v1:0` to `us.amazon.nova-pro-v1:0` (or equivalent for your model). Prepare and save the agent after changing.

---

## Bedrock Agent 424 Error — Action Group Not Calling Lambda
**Symptom:** Agent returns 424 but Lambda CloudWatch log group never appears
**Cause:** Lambda inline editor saves code as `lambda_function.py` by default. Handler was set to `diagnose_instance.lambda_handler` but file was named `lambda_function.py`
**Fix:** In Lambda → Code tab → right-click `lambda_function.py` → Rename to `diagnose_instance.py` → Deploy. Set handler to `diagnose_instance.lambda_handler` in Runtime settings.

---

## Lambda Resource-Based Policy Wrong Principal
**Symptom:** Bedrock cannot invoke Lambda — permission denied
**Cause:** Resource-based policy on Lambda had wrong principal (`lambda.amazonaws.com` instead of `bedrock.amazonaws.com`)
**Fix:** Lambda → Configuration → Permissions → Resource-based policy statements → Add:
- Service: `bedrock.amazonaws.com`
- Action: `lambda:InvokeFunction`
- Source ARN: `arn:aws:bedrock:us-east-1:<account-id>:agent/*`

---

## AgentCore Startup Failure — ModuleNotFoundError: dotenv
**Symptom:** AgentCore CloudWatch logs show `ModuleNotFoundError: No module named 'dotenv'`
**Cause:** `python-dotenv` missing from `agentcore-deployment/requirements.txt`
**Fix:** Add `python-dotenv` to `requirements.txt`, rebuild and push image.

---

## AgentCore 404 — Wrong Endpoint Names
**Symptom:** AgentCore returns 404 for `/health` and `/invoke`
**Cause:** AgentCore expects specific endpoint names: `GET /ping` and `POST /invocations`
**Fix:** Rename FastAPI endpoints:
- `/health` → `/ping`
- `/invoke` → `/invocations`

---

## AgentCore 422 — Request Body Mismatch
**Symptom:** AgentCore returns 422 Unprocessable Entity on `/invocations`
**Cause:** AgentCore sends `{"prompt": "..."}` but `InvokeRequest` expected `{"instance_id": "..."}`
**Fix:** Update `InvokeRequest` model to use `prompt: str` instead of `instance_id: str`

---

## ECR Docker Login Failure
**Symptom:** `subprocess.CalledProcessError` on `docker login` command
**Cause:** `authorizationToken` from ECR is Base64-encoded — must be decoded before passing to Docker
**Fix:**
```python
password = base64.b64decode(auth["authorizationToken"]).decode("utf-8").split(":", 1)[1]
```

---

## deploy.py Missing load_dotenv()
**Symptom:** `ValueError: Missing required environment variables` when running `deploy.py`
**Cause:** `load_settings()` called at module load time before `load_dotenv()` was added
**Fix:** Add `from dotenv import load_dotenv` and call `load_dotenv()` before `load_settings()`

---

## Two Uvicorn Processes on Same Port
**Symptom:** curl returns unexpected JSON error, no logs in uvicorn terminal
**Cause:** Stale uvicorn process still running from a previous session, new process also running — both on port 8080
**Fix:** `lsof -i :8080` to find PIDs, `kill <pid1> <pid2>`, then restart uvicorn

---

## AgentCore invoke_runtime.py — StreamingBody TypeError
**Symptom:** `TypeError: the JSON object must be str, bytes or bytearray, not StreamingBody`
**Cause:** `response["response"]` is a StreamingBody object, not raw bytes
**Fix:** Call `.read()` before `json.loads()`:
```python
result = json.loads(response["response"].read())
```

---

## Docker Build Failure in deploy.py
**Symptom:** `subprocess.CalledProcessError` on `docker build`
**Cause:** Docker Desktop not running
**Fix:** Start Docker Desktop, then re-run `python deploy.py`
