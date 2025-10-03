import os
import openai
import anthropic
from typing import Dict, Any

class AIService:
    def __init__(self, provider: str = "openai"):
        self.provider = provider
        self.demo_mode = False

        openai_key = os.getenv("OPENAI_API_KEY")
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")

        # Check if we're in demo mode (no real API keys)
        if (not openai_key or openai_key in ["your_openai_api_key_here", "demo_mode"]) and \
           (not anthropic_key or anthropic_key in ["your_anthropic_api_key_here", "demo_mode"]):
            self.demo_mode = True
            self.client = None
        elif provider == "openai":
            if not openai_key or openai_key in ["your_openai_api_key_here", "demo_mode"]:
                self.demo_mode = True
                self.client = None
            else:
                self.client = openai.OpenAI(api_key=openai_key)
        elif provider == "anthropic":
            if not anthropic_key or anthropic_key in ["your_anthropic_api_key_here", "demo_mode"]:
                self.demo_mode = True
                self.client = None
            else:
                self.client = anthropic.Anthropic(api_key=anthropic_key)
        else:
            raise ValueError(f"Unsupported AI provider: {provider}")

    async def text_to_sql(self, query: str, schema_context: str = None) -> Dict[str, Any]:
        if self.demo_mode:
            return await self._demo_response(query)

        system_prompt = self._build_system_prompt(schema_context)
        user_prompt = f"Convert this natural language query to SQL: {query}"

        if self.provider == "openai":
            return await self._openai_request(system_prompt, user_prompt)
        elif self.provider == "anthropic":
            return await self._anthropic_request(system_prompt, user_prompt)

    def _build_system_prompt(self, schema_context: str = None) -> str:
        base_prompt = """You are an expert SQL developer. Convert natural language queries to SQL statements.

Rules:
1. Generate valid SQL syntax
2. Use proper table and column names based on the schema
3. Include appropriate WHERE clauses, JOINs, and aggregations
4. Return only the SQL query, explanation, and confidence score
5. If the query is ambiguous, make reasonable assumptions

Response format should be JSON with:
- sql_query: The generated SQL statement
- explanation: Brief explanation of the query logic
- confidence: Confidence score from 0.0 to 1.0"""

        if schema_context:
            base_prompt += f"\n\nDatabase Schema:\n{schema_context}"

        return base_prompt

    async def _openai_request(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )

            import json
            result = json.loads(response.choices[0].message.content)

            return {
                "sql_query": result.get("sql_query", ""),
                "explanation": result.get("explanation", ""),
                "confidence": result.get("confidence", 0.8)
            }
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")

    async def _anthropic_request(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        try:
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                temperature=0.1,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )

            import json
            result = json.loads(response.content[0].text)

            return {
                "sql_query": result.get("sql_query", ""),
                "explanation": result.get("explanation", ""),
                "confidence": result.get("confidence", 0.8)
            }
        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")

    async def _demo_response(self, query: str) -> Dict[str, Any]:
        """Generate demo SQL responses when no API keys are configured."""
        query_lower = query.lower()

        # Simple pattern matching for demo purposes
        if "employee" in query_lower and "engineering" in query_lower:
            sql = "SELECT * FROM employees WHERE department = 'Engineering'"
            explanation = "This query selects all employees from the Engineering department"
        elif "average" in query_lower and "salary" in query_lower:
            sql = "SELECT department, AVG(salary) as avg_salary FROM employees GROUP BY department"
            explanation = "This query calculates the average salary by department"
        elif "project" in query_lower and "budget" in query_lower:
            sql = "SELECT name, budget FROM projects ORDER BY budget DESC"
            explanation = "This query lists all projects with their budgets"
        elif "highest" in query_lower and ("paid" in query_lower or "salary" in query_lower):
            sql = "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 5"
            explanation = "This query shows the top 5 highest paid employees"
        elif "count" in query_lower and "employee" in query_lower:
            sql = "SELECT department, COUNT(*) as employee_count FROM employees GROUP BY department"
            explanation = "This query counts employees by department"
        elif "employee" in query_lower:
            sql = "SELECT * FROM employees"
            explanation = "This query shows all employees"
        else:
            sql = "SELECT * FROM employees LIMIT 10"
            explanation = f"Demo query for: {query}"

        return {
            "sql_query": sql,
            "explanation": explanation + " (Demo Mode - Add your API keys for AI-generated SQL)",
            "confidence": 0.9
        }