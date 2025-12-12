# Fitbit Conversational AI POC

A proof-of-concept conversational AI assistant for Fitbit health data interactions.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up API key:
```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
```

3. Run the demo:
```bash
jupyter notebook demo.ipynb
```

## Architecture

- **mock_data.py**: Simulated Fitbit health data
- **agent.py**: LangGraph-based conversational agent
- **prompts.py**: System prompts and strategies
- **evaluation.py**: Automated evaluation framework
- **demo.ipynb**: Interactive demonstration

## Key Features

- Intent classification and routing
- Structured data retrieval
- Chain-of-Thought reasoning
- Context-aware responses
- Safety guardrails


