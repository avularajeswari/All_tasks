
import redis
from fastapi import FastAPI, HTTPException, Header

app = FastAPI()

r = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)

MAX_REQUESTS = 5
WINDOW_SECONDS = 3600

# Atomic Redis rate limiter
RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

return count
"""

def check_rate_limit(user_id: str):

    key = f"agent_limit:{user_id}"

    count = r.eval(
        RATE_LIMIT_SCRIPT,
        1,
        key,
        WINDOW_SECONDS
    )

    if count > MAX_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="429 Too Many Requests. Maximum 5 runs per hour."
        )

@app.post("/run-agent")
def run_agent_endpoint(
    query: str,
    x_user_id: str = Header(...)
):

    # Check limit before running agent
    check_rate_limit(x_user_id)

    from agent import run_agent

    result = run_agent(query)

    return {
        "status": "success",
        "response": result
    }