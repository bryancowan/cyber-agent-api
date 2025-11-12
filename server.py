from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Dict

# Import your workflow function from the exported file
# Make sure the module name matches your actual filename (without .py)
from cyberIncidentDetection import runWorkflow


class WorkflowRequest(BaseModel):
    input_as_text: str


class WorkflowResponse(BaseModel):
    # You can make this more precise, but `dict` keeps it flexible
    result: Dict[str, Any]


app = FastAPI(
    title="Cyber Incident Detection API",
    description="HTTP wrapper around the Agent Builder workflow.",
    version="1.0.0",
)


@app.post("/agent", response_model=WorkflowResponse)
async def run_agent(request: WorkflowRequest):
    """
    Accepts incident text and returns the structured detection result
    from the Agent Builder workflow.
    """
    try:
        # Call your Agent Builder-exported workflow
        # It expects an object with `input_as_text`, same as TS export.
        workflow_input = {"input_as_text": request.input_as_text}
        result = await runWorkflow(workflow_input)

        # `result` should already be a JSON-serializable dict
        return {"result": result}

    except Exception as e:
        # Optional: add logging here
        raise HTTPException(status_code=500, detail=str(e))


# Optional: for local debugging with `python server.py`
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
