from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from typing import Optional
import os
import time
from dotenv import load_dotenv

from ai_service import generate_recovery_copy
from comm_service import send_recovery_email, send_recovery_sms

load_dotenv()
app = FastAPI(title="Novoriq Intelligence Node")
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "fallback_dev_key")

request_cache = {}

def is_duplicate(lock_key: str, cooldown_seconds: int = 86400) -> bool:
    current_time = time.time()
    if lock_key in request_cache:
        if current_time - request_cache[lock_key] < cooldown_seconds:
            return True
    request_cache[lock_key] = current_time
    return False

class ChurnPayload(BaseModel):
    organization_id: str
    customer_email: str
    decline_code: str
    customer_phone: Optional[str] = None # Added for SMS

@app.post("/api/v1/trigger-churn-guard")
async def trigger_churn_guard(payload: ChurnPayload, x_internal_key: str = Header(...)):
    if x_internal_key != INTERNAL_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    lock_key = f"churn_{payload.customer_email}_{payload.decline_code}"
    if is_duplicate(lock_key):
        return {"status": "skipped", "reason": "cooldown_active"}
    
    # 1. Brain: Generate Copy
    recovery_content = generate_recovery_copy(payload.customer_email, payload.decline_code)
    
    # 2. Voice: Send Communications
    send_recovery_email(payload.customer_email, recovery_content)
    
    if payload.customer_phone:
        send_recovery_sms(payload.customer_phone, recovery_content)
    
    return {
        "status": "success",
        "recovered_channels": ["email"] + (["sms"] if payload.customer_phone else [])
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
