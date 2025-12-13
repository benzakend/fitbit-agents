import os
from dotenv import load_dotenv
load_dotenv()

from agent import FitbitAgent


def main():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable")
        return
    
    agent = FitbitAgent(api_key=api_key)
    print("Fitbit Health Assistant")
    print("=" * 50)
    print("Type 'quit' to exit\n")
    
    # LangGraph's checkpointer automatically maintains conversation history
    # using thread_id - no need to manually track it
    thread_id = "cli-session"
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
        
        if not user_input:
            continue
        
        try:
            response, _ = agent.chat(user_input, thread_id=thread_id)
            print(f"\nAssistant: {response}\n")
        except Exception as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()


