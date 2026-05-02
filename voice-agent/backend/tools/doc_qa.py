import os
import logging
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from ..models.gemini import GeminiClient
from .. import config

logger = logging.getLogger(__name__)

class DocQATool:
    def __init__(self, index_path: str = "voice-agent/backend/data/faiss_index"):
        self.index_path = index_path
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        self.gemini = GeminiClient()

    def load_documents(self, file_paths: list[str]) -> str:
        """
        Loads, splits, and indexes documents.
        """
        try:
            all_docs = []
            for path in file_paths:
                if path.endswith(".pdf"):
                    loader = PyPDFLoader(path)
                elif path.endswith(".txt"):
                    loader = TextLoader(path)
                else:
                    continue
                all_docs.extend(loader.load())

            if not all_docs:
                return "No valid documents found."

            text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
            docs = text_splitter.split_documents(all_docs)

            vectorstore = FAISS.from_documents(docs, self.embeddings)
            vectorstore.save_local(self.index_path)
            
            return f"Loaded {len(all_docs)} documents and created {len(docs)} chunks successfully."
        except Exception as e:
            logger.error(f"Error loading documents: {str(e)}")
            return f"Failed to load documents: {str(e)}"

    def answer(self, query: str) -> str:
        """
        Searches the index and generates an answer using Gemini.
        """
        if not os.path.exists(self.index_path):
            return "No documents loaded yet."

        try:
            vectorstore = FAISS.load_local(self.index_path, self.embeddings, allow_dangerous_deserialization=True)
            docs = vectorstore.similarity_search(query, k=3)
            
            if not docs:
                return "I couldn't find any relevant information in your documents."

            context = "\n\n".join([doc.page_content for doc in docs])
            prompt = (
                "Answer this question using only the context below.\n"
                f"Context: {context}\n"
                f"Question: {query}\n"
                "Answer in 2-3 sentences, plain text only."
            )
            
            # Using the chat method of gemini client for the summary
            answer = self.gemini.chat(prompt, [])
            return answer
        except Exception as e:
            logger.error(f"Error in Doc QA answer: {str(e)}")
            return "I encountered an error while searching your documents."

if __name__ == "__main__":
    # Test case
    tool = DocQATool()
    print(tool.answer("test question"))
