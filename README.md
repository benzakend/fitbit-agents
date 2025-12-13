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


**Option 1: Run the demo notebook**
```bash
jupyter notebook demo.ipynb
```
This notebook demonstrates several sample scenarios and allows for interactive exploration.

**Option 2: Use the command-line interface**
```bash
python cli.py
```
This launches an interactive session in your terminal where you can chat with the Fitbit agent in real time on mock data.

## Architecture

- **mock_data.py**: Simulated Fitbit health data
- **agent.py**: LangGraph-based conversational agent
- **prompts.py**: System prompts and strategies
- **evaluation.py**: Automated evaluation framework
- **demo.ipynb**: Interactive demonstration of the developping prossess

## Key Features

- Intent classification and routing
- Structured data retrieval
- Chain-of-Thought reasoning
- Context-aware responses
- Safety guardrails


