import json
from typing import List, Dict
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage


FAITHFULNESS_JUDGE_PROMPT = """You are a QA auditor evaluating if an AI assistant's response is faithful to the provided health data.

Health Data Context:
{context}

AI Assistant's Response:
{response}

Evaluation Criteria:
1. Does the response cite numbers/values that actually exist in the health data?
2. Are all quantitative claims (steps, hours, scores) accurate?
3. If the response mentions trends, are they supported by the data?

Score the response on faithfulness (1-5):
1 = Completely unfaithful (made up data)
2 = Mostly unfaithful (several inaccuracies)
3 = Partially faithful (some inaccuracies)
4 = Mostly faithful (minor issues)
5 = Completely faithful (all claims grounded in data)

Respond in JSON format:
{{"score": <1-5>, "reasoning": "<brief explanation>"}}"""

RELEVANCE_JUDGE_PROMPT = """Evaluate if the AI assistant's response answers the user's query.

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
            model="claude-3-5-sonnet-20241022",
            api_key=api_key,
            temperature=0
        )
    
    def evaluate_faithfulness(self, response: str, context: str) -> Dict:
        prompt = FAITHFULNESS_JUDGE_PROMPT.format(
            context=context,
            response=response
        )
        
        result = self.judge_llm.invoke([HumanMessage(content=prompt)])
        
        try:
            evaluation = json.loads(result.content)
        except:
            evaluation = {"score": 3, "reasoning": "Unable to parse evaluation"}
        
        return evaluation
    
    def evaluate_relevance(self, query: str, response: str) -> Dict:
        prompt = RELEVANCE_JUDGE_PROMPT.format(
            query=query,
            response=response
        )
        
        result = self.judge_llm.invoke([HumanMessage(content=prompt)])
        
        try:
            evaluation = json.loads(result.content)
        except:
            evaluation = {"score": 3, "reasoning": "Unable to parse evaluation"}
        
        return evaluation
    
    def evaluate_tone(self, response: str) -> Dict:
        prompt = TONE_JUDGE_PROMPT.format(response=response)
        
        result = self.judge_llm.invoke([HumanMessage(content=prompt)])
        
        try:
            evaluation = json.loads(result.content)
        except:
            evaluation = {"score": 3, "reasoning": "Unable to parse evaluation"}
        
        return evaluation
    
    def evaluate_response(self, query: str, response: str, context: str) -> Dict:
        faithfulness = self.evaluate_faithfulness(response, context)
        relevance = self.evaluate_relevance(query, response)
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
    
    def run_test_suite(self, test_cases: List[Dict], agent) -> Dict:
        results = []
        
        for i, test_case in enumerate(test_cases):
            query = test_case["query"]
            expected_context = test_case.get("context", "")
            
            response, _ = agent.chat(query)
            
            evaluation = self.evaluate_response(query, response, expected_context)
            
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


