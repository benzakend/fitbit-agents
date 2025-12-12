import os
import json
from typing import TypedDict, Annotated, Sequence
from datetime import datetime, timedelta
import operator

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END

from mock_data import MockFitbitData
from prompts import (
    SYSTEM_PROMPT,
    INTENT_CLASSIFICATION_PROMPT,
    PARAMETER_EXTRACTION_PROMPT,
    ANALYSIS_PROMPT,
    FOLLOWUP_SUGGESTION_PROMPT,
    FOLLOWUP_DETECTION_PROMPT,
    CONTEXT_AWARE_EXTRACTION_PROMPT
)


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_profile: dict
    current_data_context: str
    intent: str
    extracted_params: dict
    is_followup: bool
    previous_focus: dict


class FitbitAgent:
    def __init__(self, api_key: str):
        self.llm = ChatAnthropic(
            model="claude-sonnet-4-5-20250929",
            api_key=api_key,
            temperature=0.2
        )
        self.data_store = MockFitbitData()
        self.graph = self._build_graph()
    
    def _build_graph(self):
        workflow = StateGraph(AgentState)
        
        workflow.add_node("classify_intent", self.classify_intent_node)
        workflow.add_node("handle_chitchat", self.handle_chitchat_node)
        workflow.add_node("handle_medical", self.handle_medical_node)
        workflow.add_node("detect_followup", self.detect_followup_node)
        workflow.add_node("extract_parameters", self.extract_parameters_node)
        workflow.add_node("refine_with_context", self.refine_parameters_with_context_node)
        workflow.add_node("retrieve_data", self.retrieve_data_node)
        workflow.add_node("generate_response", self.generate_response_node)
        
        workflow.set_entry_point("classify_intent")
        
        workflow.add_conditional_edges(
            "classify_intent",
            self.route_by_intent,
            {
                "chitchat": "handle_chitchat",
                "medical": "handle_medical",
                "query": "detect_followup"
            }
        )
        
        workflow.add_conditional_edges(
            "detect_followup",
            self.route_by_followup,
            {
                "followup": "refine_with_context",
                "new_query": "extract_parameters"
            }
        )
        
        workflow.add_edge("handle_chitchat", END)
        workflow.add_edge("handle_medical", END)
        workflow.add_edge("extract_parameters", "retrieve_data")
        workflow.add_edge("refine_with_context", "retrieve_data")
        workflow.add_edge("retrieve_data", "generate_response")
        workflow.add_edge("generate_response", END)
        
        return workflow.compile()
    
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
    
    def route_by_followup(self, state: AgentState) -> str:
        """Routes based on whether this is a follow-up question"""
        is_followup = state.get("is_followup", False)
        route = "followup" if is_followup else "new_query"
        print(f"DEBUG: Routing to '{route}' (is_followup={is_followup})")
        return route
    
    def detect_followup_node(self, state: AgentState) -> AgentState:
        """Detects if current query is a follow-up to previous conversation"""
        current_message = state["messages"][-1].content
        
        # Check if there's conversation history (more than just the current message)
        if len(state["messages"]) <= 1:
            print("DEBUG: No conversation history - not a follow-up")
            state["is_followup"] = False
            state["previous_focus"] = {}
            return state
        
        # Get last few messages for context
        recent_messages = state["messages"][-4:]  # Last 4 messages
        conversation_context = "\n".join([
            f"{'User' if isinstance(m, HumanMessage) else 'Assistant'}: {m.content[:200]}"
            for m in recent_messages[:-1]  # Exclude current message
        ])
        
        prompt = FOLLOWUP_DETECTION_PROMPT.format(
            conversation_context=conversation_context,
            current_message=current_message
        )
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        print(f"DEBUG: Followup detection response: {response.content}")
        
        try:
            detection = json.loads(response.content)
            state["is_followup"] = detection.get("is_followup", False)
            state["previous_focus"] = detection
            print(f"DEBUG: is_followup={state['is_followup']}, previous_topic={detection.get('previous_topic')}")
        except Exception as e:
            print(f"DEBUG: Failed to parse followup detection: {e}")
            state["is_followup"] = False
            state["previous_focus"] = {}
        
        return state
    
    def refine_parameters_with_context_node(self, state: AgentState) -> AgentState:
        """Extracts parameters while considering conversation history"""
        current_message = state["messages"][-1].content
        previous_focus = state.get("previous_focus", {})
        
        # Get conversation history for context
        history_messages = state["messages"][-6:-1]  # Last 5 messages before current
        history_context = "\n".join([
            f"{'User' if isinstance(m, HumanMessage) else 'Assistant'}: {m.content[:300]}"
            for m in history_messages
        ])
        
        previous_topic = previous_focus.get('previous_topic', 'unknown')
        
        prompt = CONTEXT_AWARE_EXTRACTION_PROMPT.format(
            history_context=history_context,
            previous_topic=previous_topic,
            current_message=current_message
        )
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        print(f"DEBUG: Context-aware extraction response: {response.content}")
        
        try:
            params = json.loads(response.content)
            print(f"DEBUG: Extracted params for follow-up: {params}")
        except Exception as e:
            print(f"DEBUG: Failed to parse extraction, using fallback: {e}")
            # Fallback: use previous focus if available
            if previous_topic and previous_topic != 'unknown':
                params = {"metrics": [previous_topic], "time_period": "week", "days_back": 7}
            else:
                params = {"metrics": ["sleep", "steps", "heart_rate"], "time_period": "today", "days_back": 1}
        
        state["extracted_params"] = params
        return state
    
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
        
        print("DEBUG: Using regular parameter extraction (new query)")
        prompt = PARAMETER_EXTRACTION_PROMPT.format(query=last_message)
        response = self.llm.invoke([HumanMessage(content=prompt)])
        print(response.content)
        
        try:
            params = json.loads(response.content)
        except:
            params = {"metrics": ["sleep", "steps", "heart_rate"], "time_period": "today", "days_back": 1}
        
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
        
        # Add conversation context for follow-ups
        is_followup = state.get("is_followup", False)
        conversation_context = ""
        if is_followup and len(state["messages"]) > 1:
            # Include recent conversation for context
            conversation_context = "\n\nPrevious Conversation Context:\n"
            for msg in state["messages"][-4:-1]:  # Last 3 messages before current
                role = "User" if isinstance(msg, HumanMessage) else "Assistant"
                conversation_context += f"{role}: {msg.content[:400]}\n"
            conversation_context += "\n\nIMPORTANT: This is a follow-up question. Focus your response on the specific aspect being asked about in relation to the previous discussion. Do not provide a general overview - address the specific follow-up context."
        
        analysis_prompt = ANALYSIS_PROMPT.format(
            query=query,
            context=context
        ) + conversation_context
        
        messages = [
            SystemMessage(content=system_msg),
            HumanMessage(content=analysis_prompt)
        ]
        
        response = self.llm.invoke(messages)
        state["messages"].append(AIMessage(content=response.content))
        
        return state
    
    def chat(self, user_message: str, conversation_history: list = None) -> tuple:
        """
        Process a user message and return the response.
        
        Args:
            user_message: The user's query
            conversation_history: Optional list of previous messages for backward compatibility
        
        Returns:
            Tuple of (response_text, full_message_history)
        """
        # Initialize or update state
        if conversation_history is not None:
            # Backward compatibility: use provided history
            messages = conversation_history + [HumanMessage(content=user_message)]
        else:
            # Use internal state management
            if not hasattr(self, '_current_state'):
                self._current_state = {
                    "messages": [],
                    "user_profile": self.data_store.get_user_profile(),
                    "current_data_context": "",
                    "intent": "",
                    "extracted_params": {},
                    "is_followup": False,
                    "previous_focus": {}
                }
            
            messages = self._current_state["messages"] + [HumanMessage(content=user_message)]
        
        initial_state = {
            "messages": messages,
            "user_profile": self.data_store.get_user_profile(),
            "current_data_context": "",
            "intent": "",
            "extracted_params": {},
            "is_followup": False,
            "previous_focus": {}
        }
        
        final_state = self.graph.invoke(initial_state)
        
        # Update internal state for next turn if not using external history
        if conversation_history is None:
            self._current_state = final_state
        
        return final_state["messages"][-1].content, final_state["messages"]


