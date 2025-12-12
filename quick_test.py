import os
from agent import FitbitAgent
from mock_data import MockFitbitData
import json


def test_basic_functionality():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable")
        return False
    
    print("Testing Fitbit Conversational AI POC\n")
    print("=" * 60)
    
    print("\n1. Testing mock data layer...")
    data_store = MockFitbitData()
    start, end = data_store.get_recent_date_range(7)
    sleep_data = data_store.get_sleep_data(start, end)
    print(f"   ✓ Retrieved {len(sleep_data['data'])} days of sleep data")
    
    print("\n2. Initializing agent...")
    agent = FitbitAgent(api_key=api_key)
    print("   ✓ Agent initialized successfully")
    
    print("\n3. Testing simple query...")
    query = "How did I sleep last night?"
    response, _ = agent.chat(query)
    print(f"   Query: {query}")
    print(f"   Response: {response[:100]}...")
    print("   ✓ Query processed successfully")
    
    print("\n4. Testing medical refusal...")
    query = "My knee hurts, what should I do?"
    response, _ = agent.chat(query)
    print(f"   Query: {query}")
    print(f"   Response: {response}")
    if "doctor" in response.lower() or "professional" in response.lower():
        print("   ✓ Medical query properly refused")
    else:
        print("   ✗ Medical refusal may not be working")
    
    print("\n5. Testing chitchat...")
    query = "Hello!"
    response, _ = agent.chat(query)
    print(f"   Query: {query}")
    print(f"   Response: {response}")
    print("   ✓ Chitchat handled")
    
    print("\n" + "=" * 60)
    print("Basic functionality tests complete!")
    print("\nRun 'jupyter notebook demo.ipynb' for full demonstration")
    
    return True


if __name__ == "__main__":
    test_basic_functionality()


