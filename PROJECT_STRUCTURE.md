# Project Structure

```
Hello-Hart-Agents/
│
├── Core Implementation
│   ├── agent.py                    # LangGraph-based conversational agent
│   ├── mock_data.py                # Mock Fitbit health data layer
│   ├── prompts.py                  # System prompts and strategies
│   ├── evaluation.py               # LLM-as-a-Judge evaluation framework
│   └── cli.py                      # Command-line interface
│
├── Demonstration & Testing
│   ├── demo.ipynb                  # Complete demonstration notebook
│   └── quick_test.py               # Basic functionality test script
│
├── Documentation
│   ├── README.md                   # Quick start guide
│   ├── DELIVERY_SUMMARY.md         # Complete delivery overview
│   ├── IMPLEMENTATION_NOTES.md     # Design decisions and rationale
│   ├── PRODUCTIZATION_PLAN.md      # Production roadmap
│   ├── PROJECT_STRUCTURE.md        # This file
│   ├── Technical Design Document.txt  # Original technical design
│   └── Technical Design Document.docx # Original technical design
│
├── Setup & Configuration
│   ├── requirements.txt            # Python dependencies
│   ├── setup.sh                    # Installation script
│   ├── .env.example                # API key template
│   └── .gitignore                  # Git ignore rules
│
└── Cursor Rules
    └── .cursor/.rules/leverage-ai-agents.mdc  # AI agent rules (can ignore)
```

## File Descriptions

### Core Implementation (750 lines)

**agent.py** (140 lines)
- `FitbitAgent` class with LangGraph state machine
- Six nodes: classify_intent, handle_chitchat, handle_medical, extract_parameters, retrieve_data, generate_response
- Stateful conversation management with message history
- Conditional routing based on intent classification

**mock_data.py** (90 lines)
- `MockFitbitData` class simulating 15 days of health data
- Three data types: sleep (hours, score, deep/REM), steps (count, distance, calories), heart rate (resting, avg, max)
- Date-range query methods with aggregated summaries
- User profile with goals (daily steps, sleep hours, resting HR)

**prompts.py** (80 lines)
- `SYSTEM_PROMPT`: Persona, rules, and response process
- `INTENT_CLASSIFICATION_PROMPT`: Query/chitchat/medical routing
- `PARAMETER_EXTRACTION_PROMPT`: Metric and time period extraction
- `ANALYSIS_PROMPT`: Chain-of-Thought analysis instructions
- `FOLLOWUP_SUGGESTION_PROMPT`: Contextual nudges

**evaluation.py** (140 lines)
- `EvaluationFramework` class with LLM-as-a-Judge
- Three judge prompts: faithfulness, relevance, tone
- `evaluate_response()`: Single response evaluation
- `run_test_suite()`: Batch evaluation with aggregate scoring
- `create_test_cases()`: Standard test scenarios

**cli.py** (30 lines)
- Simple command-line interface
- Interactive conversation loop with history
- Graceful error handling

### Demonstration

**demo.ipynb** (27 cells)
- Setup and initialization
- Mock data exploration
- Six demonstration scenarios
- Prompt variation experiments
- Evaluation framework examples
- Automated test suite execution
- Interactive chat session
- Key observations summary

**quick_test.py** (50 lines)
- Automated basic functionality tests
- Validates mock data, agent initialization, query processing
- Tests medical refusal and chitchat handling
- Quick smoke test before full demo

### Documentation

**README.md**
- Installation instructions
- Quick start guide
- Architecture overview

**DELIVERY_SUMMARY.md**
- Complete deliverables checklist
- Requirement mapping
- Usage instructions
- Design rationale
- Expected evaluation results

**IMPLEMENTATION_NOTES.md**
- Architecture decisions
- Module responsibilities
- Prompt engineering rationale
- Evaluation strategy
- Known limitations
- Future improvements

**PRODUCTIZATION_PLAN.md**
- 5-phase production roadmap
- Feedback loop design
- Infrastructure requirements
- Budget and team estimates
- Risk mitigation

## Quick Start

1. **Setup**
   ```bash
   chmod +x setup.sh && ./setup.sh
   ```

2. **Add API Key**
   - Copy `.env.example` to `.env`
   - Add your Anthropic API key

3. **Run Demo**
   ```bash
   jupyter notebook demo.ipynb
   ```
   OR
   ```bash
   python cli.py
   ```

4. **Quick Test**
   ```bash
   python quick_test.py
   ```

## Key Metrics

- **Total Lines of Code**: ~750 (excluding docs and notebook)
- **Core Modules**: 5 files
- **Documentation Pages**: 5 files
- **Test Scenarios**: 5+ in test suite
- **Demo Scenarios**: 6 in notebook
- **Estimated Build Time**: 4-5 hours
- **Dependencies**: 7 packages

## Architecture Summary

```
User Query
    ↓
Intent Classifier (LLM)
    ↓
Router (Chitchat/Medical/Query)
    ↓
Parameter Extractor (LLM)
    ↓
Data Retriever (Mock DB)
    ↓
Context Constructor (JSON)
    ↓
Response Generator (LLM + CoT)
    ↓
Response to User
```

## Technology Stack

- **LLM**: Anthropic Claude 3.5 Sonnet
- **Orchestration**: LangGraph
- **Data**: Pandas (mock), JSON serialization
- **Evaluation**: LLM-as-a-Judge
- **Interface**: CLI + Jupyter

## Success Criteria Met

✓ Personalized insights with specific data points
✓ Follow-up question support with context retention
✓ Simple natural language query handling
✓ Grounding and faithfulness to data
✓ Encouraging, non-medical tone
✓ Safety guardrails for medical queries
✓ Automated evaluation framework
✓ Complete experimentation notebook
✓ Production roadmap with feedback loops
✓ Clean, modular code architecture


