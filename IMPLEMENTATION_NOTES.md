# Implementation Notes

## Architecture Overview

The system implements a **Router-Retriever-Generator** pattern with structured data RAG:

1. **Intent Classification**: Routes queries to appropriate handlers (query/chitchat/medical)
2. **Parameter Extraction**: Extracts metrics and time periods from natural language
3. **Data Retrieval**: Queries mock structured health data (sleep, steps, heart rate)
4. **Response Generation**: Synthesizes personalized responses using LLM with grounded context

## Key Design Decisions

### LangGraph vs LangChain
- Selected LangGraph for stateful, cyclic workflows
- Enables future enhancements like clarification loops
- Provides clear node-based architecture for different processing stages

### Chain-of-Thought Prompting
- Instructs model to analyze data before responding
- Improves trend identification and insight quality
- Ensures grounding in provided data context

### Structured Data Representation
- JSON schema for health data context
- Pre-aggregated summaries to reduce noise
- Clear separation between raw data and semantic representation

### Conversation Management
- Sliding window approach for recent context
- User profile injected in system prompt
- Message history maintained for follow-ups

## Module Responsibilities

### mock_data.py
- Simulates 15 days of Fitbit health data
- Provides methods for date-range queries
- Returns structured JSON with summaries

### prompts.py
- System prompt with persona and rules
- Intent classification instructions
- Parameter extraction templates
- Analysis and generation prompts

### agent.py
- LangGraph state machine implementation
- Six nodes: classify, chitchat, medical, extract, retrieve, generate
- Conditional routing based on intent

### evaluation.py
- LLM-as-a-Judge framework
- Three metrics: faithfulness, relevance, tone
- Automated test suite runner

### demo.ipynb
- Interactive demonstrations
- Experimentation with prompt variations
- Evaluation examples
- Test suite execution

## Prompt Engineering Rationale

### Why Chain-of-Thought?
- Improves reasoning about trends in data
- Reduces hallucination by forcing explicit analysis
- More interpretable outputs (can see reasoning)

### Why Few-Shot Learning Not Used?
- Clear structured prompts sufficient for POC
- Data format is consistent and simple
- Can add examples if quality degrades

### Why System Prompt Injection?
- Maintains persona consistency
- Ensures safety guidelines are always present
- Personalizes with user profile data

## Evaluation Strategy

### Faithfulness
- Critical for health data accuracy
- Compares cited numbers to actual context
- Prevents harmful misinformation

### Relevance
- Ensures queries are actually answered
- Prevents generic non-responses
- Validates intent classification

### Tone
- Maintains empathetic, encouraging persona
- Catches medical advice leakage
- Ensures brand consistency

## Known Limitations

1. **Mock Data**: Real Fitbit API would have richer data
2. **Simple Time Parsing**: Natural language dates are basic
3. **No Proactive Nudges**: System is reactive only
4. **Limited Memory**: Only recent conversation window
5. **No Multi-Modal**: Text only (no voice, images)

## Future Improvements

1. **Vector DB**: Long-term semantic memory
2. **Fine-tuning**: Custom model for Fitbit domain
3. **RLHF**: Learn from user feedback
4. **Multi-modal**: Voice interface, food photo logging
5. **Proactive Agents**: Scheduled check-ins and reminders


