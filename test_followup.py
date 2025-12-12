#!/usr/bin/env python3
"""Test script to verify follow-up question handling"""
import os
from agent import FitbitAgent

# Load API key from environment
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
if not ANTHROPIC_API_KEY:
    print("Error: ANTHROPIC_API_KEY not set")
    exit(1)

# Initialize agent
agent = FitbitAgent(api_key=ANTHROPIC_API_KEY)

print("=" * 70)
print("Testing Follow-up Question Handling")
print("=" * 70)
print()

# Test 1: Initial heart rate query
print("User: How is my heart rate?")
response1, history1 = agent.chat("How is my heart rate?")
print(f"Assistant: {response1}")
print()
print("-" * 70)
print()

# Test 2: Follow-up about fitness (should focus on heart rate's relation to fitness)
print("User: What does that mean for my fitness?")
response2, history2 = agent.chat("What does that mean for my fitness?", conversation_history=history1)
print(f"Assistant: {response2}")
print()
print("-" * 70)
print()

# Verify the response focuses on heart rate in relation to fitness
if "heart rate" in response2.lower() or "heart" in response2.lower() or "cardiovascular" in response2.lower():
    print("✅ PASS: Response correctly focuses on heart rate and fitness")
else:
    print("❌ FAIL: Response doesn't focus on heart rate context")
print()

# Show extracted parameters for debugging
print("=" * 70)
print("Debugging Information")
print("=" * 70)
print(f"Number of messages in history after first query: {len(history1)}")
print(f"Number of messages in history after follow-up: {len(history2)}")
