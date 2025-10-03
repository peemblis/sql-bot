from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="SQL Bot API", description="Text-to-SQL conversion API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextToSQLRequest(BaseModel):
    query: str
    schema_context: Optional[str] = None
    ai_provider: str = "openai"  # "openai" or "anthropic"

class TextToSQLResponse(BaseModel):
    sql_query: str
    explanation: str
    confidence: float

class QueryExecutionRequest(BaseModel):
    sql_query: str

class QueryExecutionResponse(BaseModel):
    results: List[Dict[str, Any]]
    columns: List[str]
    row_count: int

@app.get("/")
async def root():
    return {"message": "SQL Bot API is running"}

@app.post("/text-to-sql", response_model=TextToSQLResponse)
async def convert_text_to_sql(request: TextToSQLRequest):
    try:
        from backend.services.ai_service import AIService
        ai_service = AIService(provider=request.ai_provider)
        result = await ai_service.text_to_sql(
            query=request.query,
            schema_context=request.schema_context
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/execute-sql", response_model=QueryExecutionResponse)
async def execute_sql(request: QueryExecutionRequest):
    try:
        from backend.services.database_service import DatabaseService
        db_service = DatabaseService()
        result = await db_service.execute_query(request.sql_query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/schema")
async def get_schema():
    try:
        from backend.services.database_service import DatabaseService
        db_service = DatabaseService()
        schema = await db_service.get_schema()
        return {"schema": schema}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)