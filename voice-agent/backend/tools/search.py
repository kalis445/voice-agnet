from tavily import TavilyClient
import logging
from .. import config

logger = logging.getLogger(__name__)

class WebSearchTool:
    def __init__(self):
        self.api_key = config.TAVILY_API_KEY
        try:
            self.client = TavilyClient(api_key=self.api_key)
        except Exception as e:
            logger.error(f"Failed to initialize Tavily client: {str(e)}")
            self.client = None

    def search(self, query: str) -> str:
        """
        Performs a web search and returns formatted results.
        """
        if not self.client:
            return "Web search tool is not configured properly."
        
        try:
            logger.info(f"Searching web for: {query}")
            response = self.client.search(query, max_results=3)
            results = response.get("results", [])
            
            if not results:
                return "No results found."
            
            formatted_results = []
            for i, res in enumerate(results, 1):
                title = res.get("title", "No Title")
                content = res.get("content", "No Content")
                formatted_results.append(f"Result {i}: {title} - {content}")
            
            return "\n".join(formatted_results)
        except Exception as e:
            logger.error(f"Web search failed: {str(e)}")
            return "No results found due to a technical error."

if __name__ == "__main__":
    # Test case
    tool = WebSearchTool()
    print(tool.search("latest AI news in 2025"))
