import os
import logging
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.docstore.document import Document

logger = logging.getLogger(__name__)

class MemoryTool:
    def __init__(self, index_path: str = "voice-agent/backend/data/memory_index"):
        self.index_path = index_path
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

    def save_memory(self, user_text: str, assistant_response: str) -> None:
        """
        Saves a conversation turn to the FAISS index.
        """
        try:
            text = f"User: {user_text}\nAssistant: {assistant_response}"
            doc = Document(page_content=text)
            
            if os.path.exists(self.index_path):
                vectorstore = FAISS.load_local(self.index_path, self.embeddings, allow_dangerous_deserialization=True)
                vectorstore.add_documents([doc])
            else:
                vectorstore = FAISS.from_documents([doc], self.embeddings)
            
            vectorstore.save_local(self.index_path)
            logger.info("Memory saved to index.")
        except Exception as e:
            logger.error(f"Failed to save memory: {str(e)}")

    def recall(self, query: str, k: int = 3) -> str:
        """
        Retrieves relevant past conversation turns.
        """
        if not os.path.exists(self.index_path):
            return ""

        try:
            vectorstore = FAISS.load_local(self.index_path, self.embeddings, allow_dangerous_deserialization=True)
            results = vectorstore.similarity_search(query, k=k)
            
            if not results:
                return ""
            
            formatted = ["Relevant past context:"]
            for res in results:
                formatted.append(f"- {res.page_content}")
            
            return "\n".join(formatted)
        except Exception as e:
            logger.error(f"Failed to recall memory: {str(e)}")
            return ""

if __name__ == "__main__":
    # Test cases
    tool = MemoryTool()
    tool.save_memory("What is my name?", "You told me your name is Alice.")
    print(tool.recall("What did we talk about?"))
