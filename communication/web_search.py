#!/usr/bin/env python3
"""
WebSearcher Module - Extracted from joc_complete_code.py
========================================================
Complete web search functionality for Jo-C with Brave API integration,
DuckDuckGo fallback, search result processing, and all web search capabilities.
This system gives Jo-C access to real-time information from the internet.
"""

import os
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class WebSearcher:
    """
    Enhanced web search system with Brave API primary and DuckDuckGo fallback.
    Provides Jo-C with real-time internet search capabilities.
    """
    
    def __init__(self):
        # PRESERVED: Original session setup
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # ENHANCED: Brave Search API integration
        self.brave_api_key = os.getenv('BRAVE_SEARCH_API_KEY')
        if self.brave_api_key:
            print("Brave Search API available")
        else:
            print("Brave Search API not available - using DuckDuckGo only")
        
        # PRESERVED: DuckDuckGo fallback
        self.ddg_base_url = "https://duckduckgo.com"
        print("Enhanced WebSearcher initialized with Brave API + DuckDuckGo fallback")
    
    def search_with_brave(self, query, num_results=5):
        """ENHANCED: Search using Brave Search API"""
        if not self.brave_api_key:
            return None, "Brave API key not available"
        
        try:
            url = "https://api.search.brave.com/res/v1/web/search"
            headers = {
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "X-Subscription-Token": self.brave_api_key
            }
            params = {
                "q": query,
                "count": num_results,
                "search_lang": "en",
                "country": "us",
                "safesearch": "moderate",
                "freshness": "py"  # Past year for more current results
            }
            
            print(f"Searching with Brave API: {query}")
            response = self.session.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                # Extract web results
                web_results = data.get('web', {}).get('results', [])
                for result in web_results[:num_results]:
                    results.append({
                        'title': result.get('title', ''),
                        'url': result.get('url', ''),
                        'description': result.get('description', ''),
                        'source': 'brave'
                    })
                
                print(f"Brave API returned {len(results)} results")
                return results, None
                
            else:
                return None, f"Brave API error: {response.status_code}"
                
        except Exception as e:
            print(f"Brave API error: {e}")
            return None, str(e)
    
    def search_with_duckduckgo(self, query, num_results=5):
        """PRESERVED: DuckDuckGo fallback search"""
        try:
            print(f"Searching with DuckDuckGo: {query}")
            
            # Get search results
            search_url = f"{self.ddg_base_url}/html/"
            params = {'q': query}
            
            response = self.session.get(search_url, params=params, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                
                # Find result links
                for result in soup.find_all('a', {'class': 'result__a'})[:num_results]:
                    title = result.get_text().strip()
                    url = result.get('href', '')
                    
                    if title and url:
                        results.append({
                            'title': title,
                            'url': url,
                            'description': '',
                            'source': 'duckduckgo'
                        })
                
                print(f"[SUCCESS] DuckDuckGo returned {len(results)} results")
                return results, None
                
            else:
                return None, f"DuckDuckGo error: {response.status_code}"
                
        except Exception as e:
            print(f"[ERROR] DuckDuckGo error: {e}")
            return None, str(e)
    
    def search_and_fetch(self, query, num_results=5):
        """ENHANCED: Search with Brave API primary, DuckDuckGo fallback"""
        # Try Brave Search first
        results, error = self.search_with_brave(query, num_results)
        
        if results:
            # Brave search successful
            search_summary = self.format_search_results(results, query)
            return search_summary, "brave"
        
        # Fallback to DuckDuckGo
        print(f"[RELOAD] Brave failed ({error}), trying DuckDuckGo...")
        results, error = self.search_with_duckduckgo(query, num_results)
        
        if results:
            # DuckDuckGo search successful
            search_summary = self.format_search_results(results, query)
            return search_summary, "duckduckgo"
        
        # Both failed
        return f"I couldn't find current information about '{query}' right now. Both Brave Search and DuckDuckGo are having issues. *adjusts glasses* My search capabilities will be back soon!", "error"
    
    def format_search_results(self, results, query):
        """Format search results for Jo-C's response"""
        if not results:
            return f"I couldn't find specific information about '{query}' right now."
        
        formatted = f"Here's what I found about '{query}':\n\n"
        
        for i, result in enumerate(results, 1):
            title = result.get('title', 'No title')
            description = result.get('description', '')
            url = result.get('url', '')
            source = result.get('source', 'unknown')
            
            formatted += f"{i}. **{title}**\n"
            if description:
                formatted += f"   {description}\n"
            if url:
                formatted += f"   Source: {url}\n"
            formatted += f"   (via {source.title()})\n\n"
        
        return formatted.strip()
    
    def get_search_summary(self, query, max_results=3):
        """Get a concise search summary for quick information retrieval"""
        results, source = self.search_and_fetch(query, max_results)
        
        if source == "error":
            return results  # Return the error message
        
        return results
    
    def test_search_capabilities(self):
        """Test both search methods to verify functionality"""
        test_query = "artificial intelligence news"
        
        print("🧪 Testing search capabilities...")
        
        # Test Brave API
        if self.brave_api_key:
            brave_results, brave_error = self.search_with_brave(test_query, 2)
            if brave_results:
                print("[SUCCESS] Brave API test: PASSED")
            else:
                print(f"[ERROR] Brave API test: FAILED - {brave_error}")
        else:
            print("[WARNING] Brave API test: SKIPPED (no API key)")
        
        # Test DuckDuckGo
        ddg_results, ddg_error = self.search_with_duckduckgo(test_query, 2)
        if ddg_results:
            print("[SUCCESS] DuckDuckGo test: PASSED")
        else:
            print(f"[ERROR] DuckDuckGo test: FAILED - {ddg_error}")
        
        # Test combined search
        combined_results, source = self.search_and_fetch(test_query, 2)
        if source != "error":
            print(f"[SUCCESS] Combined search test: PASSED (used {source})")
            return True
        else:
            print("[ERROR] Combined search test: FAILED")
            return False
    
    def search_news(self, topic="current events"):
        """Specialized method for searching news"""
        news_query = f"{topic} news latest"
        return self.search_and_fetch(news_query, 5)
    
    def search_weather(self, location="current location"):
        """Specialized method for searching weather information"""
        weather_query = f"weather forecast {location}"
        return self.search_and_fetch(weather_query, 3)
    
    def search_definition(self, term):
        """Specialized method for searching definitions"""
        definition_query = f"what is {term} definition meaning"
        return self.search_and_fetch(definition_query, 3)
    
    def quick_search(self, query):
        """Quick search that returns only the first result"""
        results, source = self.search_and_fetch(query, 1)
        return results, source
    
    def set_brave_api_key(self, api_key):
        """Set or update the Brave API key"""
        self.brave_api_key = api_key
        if api_key:
            print("[SUCCESS] Brave API key updated")
        else:
            print("[WARNING] Brave API key removed")
    
    def get_search_status(self):
        """Get current status of search capabilities"""
        status = {
            "brave_available": bool(self.brave_api_key),
            "duckduckgo_available": True,  # Always available
            "session_ready": bool(self.session),
            "user_agent": self.session.headers.get('User-Agent', 'Not set')
        }
        return status

# Backward compatibility functions from original joc_complete_code.py
class OriginalWebSearcher:
    """Original WebSearcher for backward compatibility"""
    
    def __init__(self):
        # PRESERVED: Original session setup
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # ADDED: Brave Search API key initialization
        self.brave_api_key = os.getenv('BRAVE_SEARCH_API_KEY')
        if self.brave_api_key:
            print("[SUCCESS] Brave Search API key loaded")
        else:
            print("[WARNING] No Brave API key - will use DuckDuckGo fallback")
    
    def search_brave(self, query, count=5):
        """RESTORED: Search using Brave Search API"""
        if not self.brave_api_key:
            return None
        
        url = "https://api.search.brave.com/res/v1/web/search"
        headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": self.brave_api_key
        }
        params = {
            "q": query,
            "count": count,
            "offset": 0,
            "mkt": "en-US",
            "safesearch": "moderate"
        }
        
        try:
            print(f"[SEARCH] Using Brave Search API for: {query}")
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"[SUCCESS] Brave API returned {len(data.get('web', {}).get('results', []))} results")
                return data
            else:
                print(f"[WARNING] Brave API returned status {response.status_code}")
                return None
        except Exception as e:
            print(f"[ERROR] Brave search error: {e}")
            return None
    
    def search_duckduckgo_fallback(self, query):
        """PRESERVED: Original DuckDuckGo fallback method (renamed for clarity)"""
        try:
            print(f"[DUCK] Using DuckDuckGo fallback for: {query}")
            search_url = f"https://duckduckgo.com/html/?q={query}"
            response = self.session.get(search_url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                
                for result in soup.find_all('div', class_='result')[:3]:
                    title_elem = result.find('a', class_='result__a')
                    snippet_elem = result.find('a', class_='result__snippet')
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        url = title_elem.get('href', '')
                        snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                        
                        results.append({
                            'title': title,
                            'url': url,
                            'snippet': snippet
                        })
                
                if results:
                    print(f"[SUCCESS] DuckDuckGo returned {len(results)} results")
                    return {'web': {'results': results}}
                return None
        except Exception as e:
            print(f"[ERROR] DuckDuckGo search error: {e}")
            return None
    
    def search_and_fetch(self, query, fetch_first=True):
        """ENHANCED: Now tries Brave first, falls back to DuckDuckGo (preserves original interface)"""
        try:
            # ADDED: Try Brave Search API first
            brave_results = self.search_brave(query)
            if brave_results and brave_results.get('web', {}).get('results'):
                # Convert Brave format to expected format
                results = brave_results['web']['results'][:3]  # Top 3 results
                return results, None
            
            # PRESERVED: Fall back to DuckDuckGo (original logic)
            print("[RELOAD] Falling back to DuckDuckGo...")
            duckduckgo_results = self.search_duckduckgo_fallback(query)
            if duckduckgo_results and duckduckgo_results.get('web', {}).get('results'):
                results = duckduckgo_results['web']['results']
                return results, None
            
            # PRESERVED: Original error handling
            print("[ERROR] All search methods failed")
            return None, None
            
        except Exception as e:
            print(f"[ERROR] Search error: {e}")
            return None, None

def initialize_web_search():
    """Initialize and return a WebSearcher instance"""
    try:
        searcher = WebSearcher()
        
        # Test the search capabilities
        if searcher.test_search_capabilities():
            print("[SUCCESS] Web search system initialized successfully")
            return searcher
        else:
            print("[WARNING] Web search system initialized with limited capabilities")
            return searcher
            
    except Exception as e:
        print(f"[ERROR] Web search initialization error: {e}")
        return None

# Usage example and testing
if __name__ == "__main__":
    print("[SEARCH] Jo-C Web Search System Test")
    
    # Initialize web searcher
    searcher = initialize_web_search()
    
    if searcher:
        # Test search functionality
        print("\n🧪 Testing search functionality...")
        
        # Test basic search
        test_query = "artificial intelligence latest developments"
        print(f"\n[NOTE] Searching for: {test_query}")
        
        results, source = searcher.search_and_fetch(test_query, 3)
        print(f" Search completed via: {source}")
        print(" Results:")
        print(results)
        
        # Test specialized searches
        print("\n Testing weather search...")
        weather_results, _ = searcher.search_weather("New York")
        print("Weather results:", weather_results[:200] + "..." if len(weather_results) > 200 else weather_results)
        
        print("\n Testing news search...")
        news_results, _ = searcher.search_news("technology")
        print("News results:", news_results[:200] + "..." if len(news_results) > 200 else news_results)
        
        # Show search status
        print("\n Search system status:")
        status = searcher.get_search_status()
        for key, value in status.items():
            print(f"  {key}: {value}")
            
    else:
        print("[ERROR] Web search system failed to initialize")
        print("[IDEA] Make sure to install requirements:")
        print("   pip install requests beautifulsoup4 python-dotenv")
        print("[IDEA] Optionally set BRAVE_API_KEY in your .env file for enhanced search")