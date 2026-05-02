from typing import TypedDict, List, Dict, Optional
from langgraph.graph import StateGraph, END
from ..models.gemini import GeminiClient
from ..tools.search import WebSearchTool
from ..tools.doc_qa import DocQATool
from ..tools.email_tool import GmailTool
from ..tools.memory import MemoryTool
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Clients and Tools
gemini = GeminiClient()
search_tool = WebSearchTool()
doc_qa_tool = DocQATool()
email_tool = GmailTool()
memory_tool = MemoryTool()

class AgentState(TypedDict):
    user_text: str
    intent: str
    tool_result: str
    response: str
    chat_history: List[Dict]
    error: Optional[str]

# --- Node Functions ---

def detect_intent_node(state: AgentState) -> AgentState:
    try:
        # Recall relevant memories before intent detection to give context if needed (future improv)
        # memory_context = memory_tool.recall(state["user_text"])
        logger.info(f"Detecting intent for: {state['user_text']}")
        intent = gemini.detect_intent(state["user_text"])
        return {**state, "intent": intent}
    except Exception as e:
        logger.error(f"Error in detect_intent_node: {str(e)}")
        return {**state, "intent": "general_chat", "error": str(e)}

def web_search_node(state: AgentState) -> AgentState:
    try:
        result = search_tool.search(state["user_text"])
        return {**state, "tool_result": result}
    except Exception as e:
        logger.error(f"Error in web_search_node: {str(e)}")
        return {**state, "error": str(e), "tool_result": "Search failed."}

def doc_qa_node(state: AgentState) -> AgentState:
    try:
        result = doc_qa_tool.answer(state["user_text"])
        return {**state, "tool_result": result}
    except Exception as e:
        logger.error(f"Error in doc_qa_node: {str(e)}")
        return {**state, "error": str(e), "tool_result": "Document QA failed."}

def send_email_node(state: AgentState) -> AgentState:
    try:
        parsed = email_tool.parse_email_intent(state["user_text"])
        if not parsed.get("to"):
            return {**state, "tool_result": "I couldn't identify the recipient email address."}
        
        result = email_tool.send_email(parsed["to"], parsed["subject"], parsed["body"])
        return {**state, "tool_result": result}
    except Exception as e:
        logger.error(f"Error in send_email_node: {str(e)}")
        return {**state, "error": str(e), "tool_result": "Failed to send email."}

def book_meeting_node(state: AgentState) -> AgentState:
    try:
        # Using web search as fallback for meeting booking instructions for now
        result = search_tool.search(f"How to book a meeting: {state['user_text']}")
        return {**state, "tool_result": result}
    except Exception as e:
        logger.error(f"Error in book_meeting_node: {str(e)}")
        return {**state, "error": str(e), "tool_result": "Meeting booking failed."}

def general_chat_node(state: AgentState) -> AgentState:
    try:
        # Add memory recall for better conversation
        past_context = memory_tool.recall(state["user_text"])
        prompt_with_memory = state["user_text"]
        if past_context:
            prompt_with_memory = f"{past_context}\n\nUser Question: {state['user_text']}"
            
        response = gemini.chat(prompt_with_memory, state["chat_history"])
        
        # Save this interaction to memory
        memory_tool.save_memory(state["user_text"], response)
        
        return {**state, "response": response}
    except Exception as e:
        logger.error(f"Error in general_chat_node: {str(e)}")
        return {**state, "response": "Sorry, I'm having trouble chatting right now.", "error": str(e)}

def generate_response_node(state: AgentState) -> AgentState:
    try:
        response = gemini.generate_response(
            state["user_text"],
            state["tool_result"],
            state["chat_history"]
        )
        
        # Save this interaction to memory
        memory_tool.save_memory(state["user_text"], response)
        
        return {**state, "response": response}
    except Exception as e:
        logger.error(f"Error in generate_response_node: {str(e)}")
        return {**state, "response": "I processed your request but had trouble formatting the answer.", "error": str(e)}

# --- Routing Logic ---

def route_intent(state: AgentState) -> str:
    intent = state.get("intent", "general_chat")
    mapping = {
        "web_search": "web_search",
        "doc_qa": "doc_qa",
        "send_email": "send_email",
        "book_meeting": "book_meeting",
        "general_chat": "general_chat"
    }
    return mapping.get(intent, "general_chat")

# --- Build the Graph ---

workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("detect_intent", detect_intent_node)
workflow.add_node("web_search", web_search_node)
workflow.add_node("doc_qa", doc_qa_node)
workflow.add_node("send_email", send_email_node)
workflow.add_node("book_meeting", book_meeting_node)
workflow.add_node("general_chat", general_chat_node)
workflow.add_node("generate_response", generate_response_node)

# Set Entry Point
workflow.set_entry_point("detect_intent")

# Add Routing
workflow.add_conditional_edges(
    "detect_intent",
    route_intent,
    {
        "web_search": "web_search",
        "doc_qa": "doc_qa",
        "send_email": "send_email",
        "book_meeting": "book_meeting",
        "general_chat": "general_chat"
    }
)

# Connect tools to response generation
workflow.add_edge("web_search", "generate_response")
workflow.add_edge("doc_qa", "generate_response")
workflow.add_edge("send_email", "generate_response")
workflow.add_edge("book_meeting", "generate_response")

# End states
workflow.add_edge("generate_response", END)
workflow.add_edge("general_chat", END)

# Compile
agent_graph = workflow.compile()

# --- Helper Function ---

def run_agent(user_text: str, chat_history: List[Dict]) -> Dict:
    """
    Invokes the agent graph and returns the processed response and updated history.
    """
    initial_state: AgentState = {
        "user_text": user_text,
        "intent": "general_chat",
        "tool_result": "",
        "response": "",
        "chat_history": chat_history,
        "error": None
    }
    
    try:
        final_state = agent_graph.invoke(initial_state)
        
        # Update history
        updated_history = list(chat_history)
        updated_history.append({"role": "user", "content": user_text})
        updated_history.append({"role": "assistant", "content": final_state["response"]})
        
        return {
            "intent": final_state["intent"],
            "response": final_state["response"],
            "history": updated_history,
            "error": final_state["error"]
        }
    except Exception as e:
        logger.error(f"Agent execution failed: {str(e)}")
        return {
            "intent": "error",
            "response": "Sorry, something went wrong in my processing center.",
            "history": chat_history,
            "error": str(e)
        }

if __name__ == "__main__":
    # Test cases
    test_queries = [
        "Search for latest AI news",
        "Hey how are you today?",
        "Email John about the meeting tomorrow"
    ]
    
    for query in test_queries:
        print(f"\nTesting Query: '{query}'")
        result = run_agent(query, [])
        print(f"Detected Intent: {result['intent']}")
        print(f"Agent Response: {result['response']}")
