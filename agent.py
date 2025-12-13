import os
import json
from typing import TypedDict, Annotated, Sequence, Optional
from datetime import datetime, timedelta
import operator

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from mock_data import MockFitbitData
from prompts import (
    SYSTEM_PROMPT,
    INTENT_CLASSIFICATION_PROMPT,
    PARAMETER_EXTRACTION_PROMPT,
    ANALYSIS_PROMPT,
    FOLLOWUP_SUGGESTION_PROMPT
)


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_profile: dict
    current_data_context: str
    intent: str
    extracted_params: dict


class FitbitAgent:
    def __init__(self, api_key: str):
        self.llm = ChatAnthropic(
            model="claude-sonnet-4-5-20250929",
            api_key=api_key,
            temperature=0.2
        )
        self.data_store = MockFitbitData()
        self.checkpointer = MemorySaver()  # In-memory conversation persistence
        self.graph = self._build_graph()
    
    def _build_graph(self):
        workflow = StateGraph(AgentState)
        
        workflow.add_node("classify_intent", self.classify_intent_node)
        workflow.add_node("handle_chitchat", self.handle_chitchat_node)
        workflow.add_node("handle_medical", self.handle_medical_node)
        workflow.add_node("extract_parameters", self.extract_parameters_node) # in case of query
        workflow.add_node("retrieve_data", self.retrieve_data_node)
        workflow.add_node("generate_response", self.generate_response_node)
        
        workflow.set_entry_point("classify_intent")
        
        workflow.add_conditional_edges(
            "classify_intent",
            self.route_by_intent,
            {
                "chitchat": "handle_chitchat",
                "medical": "handle_medical",
                "query": "extract_parameters"
            }
        )
        
        workflow.add_edge("handle_chitchat", END)
        workflow.add_edge("handle_medical", END)
        workflow.add_edge("extract_parameters", "retrieve_data")
        workflow.add_edge("retrieve_data", "generate_response")
        workflow.add_edge("generate_response", END)
        
        return workflow.compile(checkpointer=self.checkpointer)
    
    def classify_intent_node(self, state: AgentState) -> AgentState:
        last_message = state["messages"][-1].content
        
        prompt = INTENT_CLASSIFICATION_PROMPT.format(message=last_message)
        response = self.llm.invoke([HumanMessage(content=prompt)])
        
        intent = response.content.strip().lower()
        if "query" in intent:
            state["intent"] = "query"
        elif "medical" in intent:
            state["intent"] = "medical"
        else:
            state["intent"] = "chitchat"
        
        return state
    
    def route_by_intent(self, state: AgentState) -> str:
        return state["intent"]
    
    def handle_chitchat_node(self, state: AgentState) -> AgentState:
        user_name = state["user_profile"]["name"]
        response = self.llm.invoke([
            SystemMessage(content=f"You are a friendly Fitbit health coach. Respond warmly to greetings. User's name is {user_name}."),
            state["messages"][-1]
        ])
        
        state["messages"].append(AIMessage(content=response.content))
        return state
    
    def handle_medical_node(self, state: AgentState) -> AgentState:
        response = "I'm your fitness coach, not a doctor. Please consult a healthcare professional for medical concerns."
        state["messages"].append(AIMessage(content=response))
        return state
    
    def extract_parameters_node(self, state: AgentState) -> AgentState:
        last_message = state["messages"][-1].content
        
        # Build context from recent conversation (last 3 messages for context)
        recent_context = ""
        if len(state["messages"]) > 1:
            recent_messages = state["messages"][-3:-1]  # Get 2 messages before current
            recent_context = "\n".join([
                f"{'User' if isinstance(m, HumanMessage) else 'Assistant'}: {m.content[:200]}"
                for m in recent_messages
            ])
        
        prompt = PARAMETER_EXTRACTION_PROMPT.format(
            query=last_message,
            conversation_context=recent_context if recent_context else "No prior context"
        )
        response = self.llm.invoke([HumanMessage(content=prompt)])
        # print(response.content)
        
        try:
            params = json.loads(response.content)
            # If it's a follow-up question or vague query, fetch broader data
            if recent_context and params.get("days_back", 1) <= 1:
                params["days_back"] = 7  # Get week of data for contextual follow-ups
        except:
            params = {"metrics": ["sleep", "steps", "heart_rate"], "time_period": "this_week", "days_back": 7}
        
        state["extracted_params"] = params
        return state
    
    def retrieve_data_node(self, state: AgentState) -> AgentState:
        params = state["extracted_params"]
        days_back = params.get("days_back", 7)
        
        start_date, end_date = self.data_store.get_recent_date_range(days_back)
        
        context_data = []
        metrics = params.get("metrics", ["sleep", "steps", "heart_rate"])
        
        if "sleep" in metrics:
            sleep_data = self.data_store.get_sleep_data(start_date, end_date)
            if sleep_data:
                context_data.append(sleep_data)
        
        if "steps" in metrics:
            steps_data = self.data_store.get_steps_data(start_date, end_date)
            if steps_data:
                context_data.append(steps_data)
        
        if "heart_rate" in metrics:
            hr_data = self.data_store.get_hr_data(start_date, end_date)
            if hr_data:
                context_data.append(hr_data)
        
        state["current_data_context"] = json.dumps(context_data, indent=2)
        return state
    
    def generate_response_node(self, state: AgentState) -> AgentState:
        user_profile = state["user_profile"]
        system_msg = SYSTEM_PROMPT.format(
            name=user_profile["name"],
            age=user_profile["age"],
            goals=json.dumps(user_profile["goals"])
        )
        
        query = state["messages"][-1].content
        context = state["current_data_context"]
        
        # Include conversation history for contextual responses
        conversation_context = ""
        if len(state["messages"]) > 1:
            recent_messages = state["messages"][-4:-1]  # Last 3 messages before current
            conversation_context = "\n".join([
                f"{'User' if isinstance(m, HumanMessage) else 'Assistant'}: {m.content[:300]}"
                for m in recent_messages
            ])
        
        analysis_prompt = ANALYSIS_PROMPT.format(
            query=query,
            context=context,
            conversation_history=conversation_context if conversation_context else "No prior conversation"
        )
        
        messages = [
            SystemMessage(content=system_msg),
            HumanMessage(content=analysis_prompt)
        ]
        
        response = self.llm.invoke(messages)
        state["messages"].append(AIMessage(content=response.content))
        
        return state
    
    def chat(self, user_message: str, thread_id: str = "default") -> tuple:
        """
        Process a user message and return a response.
        LangGraph automatically maintains conversation history using checkpointer.
        
        Args:
            user_message: The user's query
            thread_id: Unique identifier for this conversation thread (default: "default")
                      Use the same thread_id to maintain conversation context
        
        Returns:
            tuple: (response_text, thread_id)
        """
        initial_state = {
            "messages": [HumanMessage(content=user_message)],
            "user_profile": self.data_store.get_user_profile(),
            "current_data_context": "",
            "intent": "",
            "extracted_params": {}
        }
        
        # LangGraph automatically loads previous messages from checkpointer using thread_id
        config = {"configurable": {"thread_id": thread_id}}
        final_state = self.graph.invoke(initial_state, config)
        
        return final_state["messages"][-1].content, thread_id
    
    def get_conversation_history(self, thread_id: str = "default") -> list:
        """
        Get the conversation history for a specific thread.
        
        Args:
            thread_id: The conversation thread ID
            
        Returns:
            list: List of messages in the conversation
        """
        config = {"configurable": {"thread_id": thread_id}}
        state = self.graph.get_state(config)
        return state.values.get("messages", []) if state.values else []


