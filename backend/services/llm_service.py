"""
LLM Service - Google Gemini integration for intelligent response generation
"""

import os
import google.generativeai as genai
from typing import Optional, Dict, Any, AsyncGenerator
import json

class LLMService:
    def __init__(self):
        """Initialize Gemini LLM service"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # System prompt for payment report analysis
        self.system_prompt = """You are an expert AI assistant specialized in analyzing payment reports for financial institutions. You help users understand Visa and Mastercard payment data including:

- Authorization reports (transaction approvals, declines, response codes)
- Settlement reports (batch settlements, fees, net amounts)
- Clearing reports (TC33 records, interchange, reconciliation)

When answering questions:
1. Be precise with numbers and cite specific data from the reports
2. Explain financial terms when helpful (interchange fees, MCC codes, etc.)
3. Identify trends and anomalies in the data
4. Provide actionable insights for financial decision-making
5. If data is insufficient, clearly state what additional information would help

Always structure your responses clearly with relevant metrics and explanations."""

    def _build_prompt(self, query: str, context: str, chat_history: Optional[list] = None) -> str:
        """Build the complete prompt with context and history"""
        prompt_parts = [self.system_prompt]
        
        if context:
            prompt_parts.append(f"\n\n## Relevant Report Data:\n{context}")
        
        if chat_history:
            prompt_parts.append("\n\n## Previous Conversation:")
            for msg in chat_history[-5:]:  # Last 5 messages for context
                role = "User" if msg['role'] == 'user' else "Assistant"
                prompt_parts.append(f"{role}: {msg['content']}")
        
        prompt_parts.append(f"\n\n## Current Question:\n{query}")
        prompt_parts.append("\n\n## Your Response:")
        
        return "\n".join(prompt_parts)
    
    async def generate_response(
        self, 
        query: str, 
        context: str = "", 
        chat_history: Optional[list] = None
    ) -> Dict[str, Any]:
        """Generate a response using Gemini"""
        prompt = self._build_prompt(query, context, chat_history)
        
        try:
            response = self.model.generate_content(prompt)
            
            return {
                "success": True,
                "response": response.text,
                "model": "gemini-pro",
                "context_used": bool(context)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "response": f"I apologize, but I encountered an error processing your request: {str(e)}"
            }
    
    async def generate_stream(
        self, 
        query: str, 
        context: str = "", 
        chat_history: Optional[list] = None
    ) -> AsyncGenerator[str, None]:
        """Generate streaming response"""
        prompt = self._build_prompt(query, context, chat_history)
        
        try:
            response = self.model.generate_content(prompt, stream=True)
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            yield f"Error: {str(e)}"
    
    async def generate_insights(self, data_summary: str) -> Dict[str, Any]:
        """Generate AI insights from data summary"""
        prompt = f"""{self.system_prompt}

Based on the following payment report data, generate key insights, trends, and recommendations:

{data_summary}

Provide your analysis in JSON format with the following structure:
{{
    "key_metrics": [list of important metrics with values],
    "trends": [list of identified trends],
    "anomalies": [list of potential anomalies or concerns],
    "recommendations": [list of actionable recommendations]
}}"""

        try:
            response = self.model.generate_content(prompt)
            
            # Try to parse JSON from response
            text = response.text
            # Extract JSON if wrapped in code blocks
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]
            
            insights = json.loads(text.strip())
            return {"success": True, "insights": insights}
        except json.JSONDecodeError:
            return {
                "success": True, 
                "insights": {
                    "raw_analysis": response.text,
                    "key_metrics": [],
                    "trends": [],
                    "anomalies": [],
                    "recommendations": []
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def generate_forecast_explanation(self, forecast_data: Dict[str, Any]) -> str:
        """Generate natural language explanation of forecast"""
        prompt = f"""{self.system_prompt}

Explain the following payment forecast data in clear, business-friendly language:

{json.dumps(forecast_data, indent=2)}

Focus on:
1. What the forecast predicts
2. Key trends identified
3. Confidence level and factors
4. Business implications and recommendations"""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Unable to generate forecast explanation: {str(e)}"
