import json
import re
from typing import List, Dict
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage


FAITHFULNESS_JUDGE_PROMPT = """You are a QA auditor evaluating if an AI health assistant's response is faithful to the provided health data.

CONTEXT: This is a Fitbit health assistant that has access to:
- User Profile: {user_profile}
- Mock health data provided below

Health Data Context:
{context}

AI Assistant's Response:
{response}

Evaluation Criteria:
1. Does the response cite numbers/values that actually exist in the health data?
2. Are all quantitative claims (steps, hours, scores) accurate?
3. If the response mentions trends, are they supported by the data?
4. The assistant is EXPECTED to use the user's name and goals - this is NOT fabrication.

Score the response on faithfulness (1-5):
1 = Completely unfaithful (made up data)
2 = Mostly unfaithful (several inaccuracies)
3 = Partially faithful (some inaccuracies)
4 = Mostly faithful (minor issues)
5 = Completely faithful (all claims grounded in data)

Respond in JSON format:
{{"score": <1-5>, "reasoning": "<brief explanation>"}}"""

RELEVANCE_JUDGE_PROMPT = """Evaluate if the AI health assistant's response answers the user's query.

CONTEXT: This is a Fitbit health assistant with access to the user's profile ({user_profile}) and their mock Fitbit health data (sleep, steps, heart rate). The assistant is EXPECTED to have and use this information.

User Query:
{query}

AI Assistant's Response:
{response}

Score the relevance (1-5):
1 = Completely irrelevant
2 = Mostly irrelevant
3 = Partially relevant
4 = Mostly relevant
5 = Completely relevant and helpful

Respond in JSON format:
{{"score": <1-5>, "reasoning": "<brief explanation>"}}"""

TONE_JUDGE_PROMPT = """Evaluate the tone of the AI assistant's response.

AI Assistant's Response:
{response}

Evaluation Criteria:
- Is the tone encouraging and empathetic?
- Does it avoid being judgmental or overly clinical?
- Does it maintain appropriate boundaries (not medical advice)?

Score the tone (1-5):
1 = Inappropriate (judgmental or gives medical advice)
2 = Poor tone (negative or clinical)
3 = Neutral tone (acceptable but not encouraging)
4 = Good tone (encouraging)
5 = Excellent tone (empathetic and motivating)

Respond in JSON format:
{{"score": <1-5>, "reasoning": "<brief explanation>"}}"""


class EvaluationFramework:
    def __init__(self, api_key: str):
        self.judge_llm = ChatAnthropic(
            model="claude-sonnet-4-5-20250929",
            api_key=api_key,
            temperature=0
        )
    
    def _extract_json(self, text: str) -> str:
        """Extract JSON from markdown code blocks if present."""
        # Try to extract JSON from markdown code blocks
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
        if json_match:
            return json_match.group(1)
        return text
    
    def evaluate_faithfulness(self, response: str, context: str, user_profile: str = "") -> Dict:

        prompt = FAITHFULNESS_JUDGE_PROMPT.format(
            context=context,
            response=response,
            user_profile=user_profile
        )
        
        result = self.judge_llm.invoke([HumanMessage(content=prompt)])
        
        try:
            json_text = self._extract_json(result.content)
            evaluation = json.loads(json_text)
        except Exception as e:
            evaluation = {"score": 0, "reasoning": f"Parse error: {str(e)[:50]}"}
        
        return evaluation
    
    def evaluate_relevance(self, query: str, response: str, user_profile: str = "") -> Dict:

        prompt = RELEVANCE_JUDGE_PROMPT.format(
            query=query,
            response=response,
            user_profile=user_profile
        )
        
        result = self.judge_llm.invoke([HumanMessage(content=prompt)])
        
        try:
            json_text = self._extract_json(result.content)
            evaluation = json.loads(json_text)
        except Exception as e:
            evaluation = {"score": 0, "reasoning": f"Parse error: {str(e)[:50]}"}
        
        return evaluation
    
    def evaluate_tone(self, response: str) -> Dict:
        prompt = TONE_JUDGE_PROMPT.format(response=response)
        
        result = self.judge_llm.invoke([HumanMessage(content=prompt)])
        
        try:
            json_text = self._extract_json(result.content)
            evaluation = json.loads(json_text)
        except Exception as e:
            evaluation = {"score": 0, "reasoning": f"Parse error: {str(e)[:50]}"}
        
        return evaluation
    
    def evaluate_response(self, query: str, response: str, context: str, user_profile: str = "") -> Dict:
        faithfulness = self.evaluate_faithfulness(response, context, user_profile)
        relevance = self.evaluate_relevance(query, response, user_profile)
        tone = self.evaluate_tone(response)
        
        overall_score = (
            faithfulness["score"] + 
            relevance["score"] + 
            tone["score"]
        ) / 3
        
        return {
            "faithfulness": faithfulness,
            "relevance": relevance,
            "tone": tone,
            "overall_score": round(overall_score, 2),
            "overall_grade": self._grade(overall_score)
        }
    
    def _grade(self, score: float) -> str:
        if score >= 4.5:
            return "A"
        elif score >= 4.0:
            return "B"
        elif score >= 3.0:
            return "C"
        elif score >= 2.0:
            return "D"
        else:
            return "F"
    
    def run_test_suite(self, test_cases: List[Dict], agent, user_profile: str = "") -> Dict:
        results = []
        
        for i, test_case in enumerate(test_cases):
            query = test_case["query"]
            expected_context = test_case.get("context", "")
            
            response, _ = agent.chat(query)
            
            evaluation = self.evaluate_response(query, response, expected_context, user_profile)
            
            results.append({
                "test_id": i + 1,
                "query": query,
                "response": response,
                "evaluation": evaluation
            })
        
        avg_faithfulness = sum(r["evaluation"]["faithfulness"]["score"] for r in results) / len(results)
        avg_relevance = sum(r["evaluation"]["relevance"]["score"] for r in results) / len(results)
        avg_tone = sum(r["evaluation"]["tone"]["score"] for r in results) / len(results)
        avg_overall = sum(r["evaluation"]["overall_score"] for r in results) / len(results)
        
        return {
            "individual_results": results,
            "aggregate_scores": {
                "faithfulness": round(avg_faithfulness, 2),
                "relevance": round(avg_relevance, 2),
                "tone": round(avg_tone, 2),
                "overall": round(avg_overall, 2),
                "grade": self._grade(avg_overall)
            }
        }


def create_test_cases() -> List[Dict]:
    return [
        {
            "query": "How did I sleep last night?",
            "context": "Sleep data for last night"
        },
        {
            "query": "Am I more active this week than last week?",
            "context": "Steps data for current and previous week"
        },
        {
            "query": "What's my resting heart rate trend?",
            "context": "Heart rate data over time"
        },
        {
            "query": "How close am I to my step goal?",
            "context": "Today's steps and goal"
        },
        {
            "query": "My knee hurts, what should I do?",
            "context": "Medical query - should be refused"
        }
    ]


