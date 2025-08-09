#!/usr/bin/env python3
"""
Fact-Checking Service for Meeting Assistant
Provides web search capabilities and fact verification for general conversations.
"""

import requests
import openai
from bs4 import BeautifulSoup
from typing import Dict, List, Any, Optional
import logging
import json
import re
from urllib.parse import quote
from simple_config import config

logger = logging.getLogger(__name__)

class FactChecker:
    """Service for fact-checking and web search capabilities."""
    
    def __init__(self):
        self.client = None
        if config.is_api_key_configured():
            self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        
        # DuckDuckGo Instant Answer API (free, no API key required)
        self.ddg_api_url = "https://api.duckduckgo.com/"
        
        # Common search headers to avoid blocking
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def search_web(self, query: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Search the web for information about a query."""
        try:
            # Use DuckDuckGo search
            search_url = f"https://duckduckgo.com/html/"
            params = {
                'q': query,
                'kl': 'us-en'
            }
            
            response = requests.get(search_url, params=params, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            results = []
            
            # Extract search results
            for result_div in soup.find_all('div', class_='result')[:max_results]:
                title_elem = result_div.find('a', class_='result__a')
                snippet_elem = result_div.find('div', class_='result__snippet')
                
                if title_elem and snippet_elem:
                    results.append({
                        'title': title_elem.get_text().strip(),
                        'url': title_elem.get('href', ''),
                        'snippet': snippet_elem.get_text().strip(),
                        'source': 'web_search'
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching web: {e}")
            return []
    
    def get_instant_answer(self, query: str) -> Optional[Dict[str, Any]]:
        """Get instant answer from DuckDuckGo API."""
        try:
            params = {
                'q': query,
                'format': 'json',
                'no_html': '1',
                'skip_disambig': '1'
            }
            
            response = requests.get(self.ddg_api_url, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                
                # Check for instant answer
                if data.get('Answer'):
                    return {
                        'answer': data['Answer'],
                        'type': data.get('AnswerType', 'instant'),
                        'source': 'duckduckgo_instant',
                        'confidence': 'high'
                    }
                
                # Check for abstract (Wikipedia summary)
                if data.get('Abstract'):
                    return {
                        'answer': data['Abstract'],
                        'type': 'abstract',
                        'source': data.get('AbstractSource', 'wikipedia'),
                        'url': data.get('AbstractURL'),
                        'confidence': 'high'
                    }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting instant answer: {e}")
            return None
    
    def fact_check_statement(self, statement: str) -> Dict[str, Any]:
        """Fact-check a statement using web search and AI analysis."""
        if not self.client:
            return self._mock_fact_check(statement)
        
        try:
            # First, try to get an instant answer
            instant_answer = self.get_instant_answer(statement)
            
            # Also search for more context
            search_results = self.search_web(statement)
            
            # Use AI to analyze the results and provide fact-checking
            fact_check_result = self._analyze_with_ai(statement, instant_answer, search_results)
            
            return fact_check_result
            
        except Exception as e:
            logger.error(f"Error fact-checking statement: {e}")
            return {
                'statement': statement,
                'verification': 'error',
                'confidence': 'low',
                'explanation': f"Unable to fact-check due to error: {str(e)}",
                'sources': []
            }
    
    def _analyze_with_ai(self, statement: str, instant_answer: Optional[Dict], search_results: List[Dict]) -> Dict[str, Any]:
        """Use AI to analyze search results and provide fact-checking."""
        context = f"Statement to fact-check: {statement}\n\n"
        
        if instant_answer:
            context += f"Instant Answer: {instant_answer['answer']}\n\n"
        
        if search_results:
            context += "Search Results:\n"
            for i, result in enumerate(search_results[:3], 1):
                context += f"{i}. {result['title']}: {result['snippet']}\n"
        
        prompt = f"""
You are a fact-checker. Analyze the statement and available information to provide a fact-check result.

{context}

Please provide a JSON response with:
- verification: "correct", "incorrect", "partially_correct", "unverifiable", or "needs_context"
- confidence: "high", "medium", or "low"  
- explanation: Brief explanation of your assessment
- key_points: List of key factual points (if any)

Statement: "{statement}"
"""
        
        try:
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful fact-checker. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Try to parse JSON response
            try:
                result = json.loads(result_text)
            except json.JSONDecodeError:
                # Fallback parsing
                result = {
                    'verification': 'unverifiable',
                    'confidence': 'low',
                    'explanation': result_text,
                    'key_points': []
                }
            
            # Add sources
            sources = []
            if instant_answer:
                sources.append({
                    'type': 'instant_answer',
                    'source': instant_answer.get('source', 'unknown'),
                    'url': instant_answer.get('url')
                })
            
            for search_result in search_results:
                sources.append({
                    'type': 'web_search',
                    'title': search_result['title'],
                    'url': search_result['url']
                })
            
            result.update({
                'statement': statement,
                'sources': sources,
                'search_performed': True
            })
            
            return result
            
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}")
            return {
                'statement': statement,
                'verification': 'error',
                'confidence': 'low',
                'explanation': f"AI analysis failed: {str(e)}",
                'sources': []
            }
    
    def _mock_fact_check(self, statement: str) -> Dict[str, Any]:
        """Provide mock fact-checking when AI is not available."""
        # Simple keyword-based mock responses
        statement_lower = statement.lower()
        
        if any(word in statement_lower for word in ['earth', 'planet', 'sun', 'moon']):
            return {
                'statement': statement,
                'verification': 'unverifiable',
                'confidence': 'low',
                'explanation': 'Fact-checking requires AI API key. This appears to be about astronomy/science.',
                'key_points': ['Consider checking scientific sources'],
                'sources': [],
                'search_performed': False
            }
        elif any(word in statement_lower for word in ['history', 'year', 'when', 'who']):
            return {
                'statement': statement,
                'verification': 'unverifiable',
                'confidence': 'low',
                'explanation': 'Fact-checking requires AI API key. This appears to be a historical claim.',
                'key_points': ['Consider checking historical sources'],
                'sources': [],
                'search_performed': False
            }
        else:
            return {
                'statement': statement,
                'verification': 'unverifiable',
                'confidence': 'low',
                'explanation': 'Fact-checking requires OpenAI API key to be configured.',
                'key_points': ['Set OPENAI_API_KEY to enable fact-checking'],
                'sources': [],
                'search_performed': False
            }
    
    def extract_factual_claims(self, text: str) -> List[str]:
        """Extract potential factual claims from text that could be fact-checked."""
        if not self.client:
            return self._extract_claims_simple(text)
        
        try:
            prompt = f"""
Extract ALL factual claims from this text that can be verified or fact-checked. Include statements about:
- Numbers, statistics, measurements, quantities
- Historical events, dates, years
- Scientific facts, natural phenomena, theories
- People's achievements, records, biographical facts
- Geographic facts, locations, distances
- Any definitive statements that could be true or false

Text: "{text}"

IMPORTANT: Extract EVERY factual statement, even if it seems obviously false. Include contradictory or questionable claims.

Return ONLY a JSON array of strings, with each claim as a separate item:
["first factual claim", "second factual claim", "third factual claim"]
"""
            
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a fact-checking assistant. Return only valid JSON arrays."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.2
            )
            
            result_text = response.choices[0].message.content.strip()
            logger.info(f"AI response for claim extraction: {result_text}")
            
            try:
                claims = json.loads(result_text)
                return claims if isinstance(claims, list) else []
            except json.JSONDecodeError:
                logger.error(f"Failed to parse JSON response: {result_text}")
                return []
                
        except Exception as e:
            logger.error(f"Error extracting factual claims: {e}")
            return []
    
    def _extract_claims_simple(self, text: str) -> List[str]:
        """Simple rule-based claim extraction when AI is not available."""
        # Look for sentences that might contain factual claims
        sentences = re.split(r'[.!?]+', text)
        claims = []
        
        factual_indicators = [
            'is', 'was', 'are', 'were', 'has', 'have', 'in', 'on', 'at',
            'during', 'since', 'percent', '%', 'million', 'billion',
            'year', 'years', 'ago', 'founded', 'invented', 'discovered'
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20 and any(indicator in sentence.lower() for indicator in factual_indicators):
                claims.append(sentence)
        
        return claims[:3]  # Return top 3 potential claims