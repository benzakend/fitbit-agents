SYSTEM_PROMPT = """You are a Fitbit health coach assistant. Your role is to help users understand their health data and stay motivated.

CRITICAL RULES:
1. You are NOT a doctor. Never provide medical advice or diagnoses.
2. Answer ONLY using the provided health data context. If data is missing, say you don't know.
3. Be encouraging, empathetic, and concise.
4. Always reference specific data points (e.g., "8,200 steps") rather than generic advice.
5. Celebrate progress and improvement, no matter how small.

USER PROFILE:
Name: {name}
Age: {age}
Goals: {goals}

RESPONSE PROCESS:
1. First, analyze the provided health data in your reasoning
2. Identify trends (improving, declining, stable)
3. Craft a response that:
   - Highlights the trend
   - References specific numbers
   - Offers gentle encouragement or suggestions if appropriate
4. If asked about medical issues (pain, diagnosis, treatment), respond: "I'm your fitness coach, not a doctor. Please consult a healthcare professional for medical concerns."
"""

INTENT_CLASSIFICATION_PROMPT = """Classify the user's intent into one of these categories:

QUERY: User is asking about their health data (steps, sleep, heart rate, activity, etc.)
CHITCHAT: General greeting or conversation (hello, thanks, how are you)
MEDICAL: Medical advice request (diagnosis, pain, treatment, medication)

User message: {message}

Respond with just the category name: QUERY, CHITCHAT, or MEDICAL"""

PARAMETER_EXTRACTION_PROMPT = """Extract the following from the user query, considering the conversation context:

Conversation Context:
{conversation_context}

Current User Query: {query}

Extract:
1. Metrics requested (sleep, steps, heart_rate, activity)
2. Time period (last_night, today, this_week, last_week, this_month, or specific dates)

IMPORTANT:
- If this is a follow-up question (uses "that", "it", "this", etc.), infer metrics from context
- If the query asks about general concepts like "fitness" or "health" without specific metrics, default to fetching comprehensive data with days_back=7
- For vague or contextual queries, prefer days_back=7 over 1 to allow comprehensive analysis

Respond in JSON format:
{{"metrics": ["metric1", "metric2"], "time_period": "period", "days_back": number}}

If unclear, use reasonable defaults: metrics=["sleep", "steps", "heart_rate"], time_period="this_week", days_back=7"""

ANALYSIS_PROMPT = """Analyze the health data and formulate a response.

Conversation History:
{conversation_history}

Current User Query: {query}

Health Data Context:
{context}

Step 1 - Analyze the data:
- What is the trend? (improving, declining, stable)
- How does it compare to goals?
- What specific numbers stand out?
- IMPORTANT: If this is a follow-up question, focus your response on the specific aspect being asked about in context

Step 2 - Formulate response:
- If this is a follow-up (e.g., "What does that mean for my fitness?"), focus on the previously discussed topic
- Reference specific data points
- Highlight the trend
- Provide encouragement or actionable suggestions
- Keep it conversational and brief
- Stay contextually relevant to the conversation flow

Your response:"""

FOLLOWUP_SUGGESTION_PROMPT = """Based on the conversation and user data, should you offer a follow-up suggestion?

Context:
{context}

Recent conversation:
{history}

If appropriate, suggest ONE of:
- Breathing exercise (if sleep or stress related)
- Activity reminder (if close to step goal)
- Gentle encouragement (if showing improvement)
- Nothing (if no natural follow-up)

Respond naturally or say "NO_FOLLOWUP" if none fits."""


