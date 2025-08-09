#!/usr/bin/env python3
"""
Enhanced Suggestion Engine for Meeting Assistant
Provides interactive general conversations with fact-checking, topic detection, and dynamic suggestions.
"""

import openai
import json
import re
from typing import List, Dict, Any, Optional, Set
from simple_config import config
from fact_checker import FactChecker
import logging

logger = logging.getLogger(__name__)

class EnhancedSuggestionEngine:
    """Enhanced suggestion engine with fact-checking and interactive conversation capabilities."""
    
    def __init__(self):
        self.client = None
        if config.is_api_key_configured():
            self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        
        self.context_documents = ""
        self.meeting_type = "general"
        self.conversation_history = []
        self.discussed_topics = set()
        self.fact_checker = FactChecker()
        
        # Track conversation state
        self.conversation_depth = 0
        self.current_topics = []
        self.fact_checks_performed = []
    
    def set_context(self, documents: str, meeting_type: str):
        """Set the context documents and meeting type."""
        self.context_documents = documents
        self.meeting_type = meeting_type
        logger.info(f"Context set: {len(documents)} characters, meeting type: {meeting_type}")
    
    def add_to_conversation_history(self, user_input: str):
        """Add user input to conversation history for better context."""
        self.conversation_history.append(user_input)
        # Keep only last 10 exchanges for context
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]
        
        # Update conversation depth and topics
        self.conversation_depth += 1
        topics = self._extract_topics(user_input)
        self.current_topics.extend(topics)
        self.discussed_topics.update(topics)
    
    def generate_enhanced_suggestions(self, user_input: str, include_fact_check: bool = True) -> Dict[str, Any]:
        """Generate enhanced suggestions with multiple types and fact-checking."""
        self.add_to_conversation_history(user_input)
        
        result = {
            'suggestions': [],
            'fact_checks': [],
            'topic_suggestions': [],
            'conversation_flow': self._analyze_conversation_flow(),
            'meta': {
                'conversation_depth': self.conversation_depth,
                'topics_discussed': len(self.discussed_topics),
                'fact_checks_count': len(self.fact_checks_performed)
            }
        }
        
        # Generate different types of suggestions based on meeting type
        if self.meeting_type == 'general':
            result['suggestions'] = self._generate_general_conversation_suggestions(user_input)
            result['topic_suggestions'] = self._generate_topic_suggestions(user_input)
        else:
            # Fallback to original suggestion logic for non-general meetings
            result['suggestions'] = self._generate_basic_suggestions(user_input)
        
        # Provide contextual facts if enabled
        if include_fact_check and self.meeting_type == 'general':
            result['fact_checks'] = self._provide_contextual_facts(user_input)
        
        return result
    
    def _generate_general_conversation_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Generate enhanced suggestions for general conversations."""
        if not self.client:
            return self._generate_mock_general_suggestions(user_input)
        
        try:
            # Build enhanced prompt for general conversation
            prompt = self._build_general_conversation_prompt(user_input)
            
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": self._get_general_conversation_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.7
            )
            
            suggestions_text = response.choices[0].message.content.strip()
            return self._parse_enhanced_suggestions(suggestions_text)
            
        except Exception as e:
            logger.error(f"Error generating enhanced suggestions: {e}")
            return self._generate_mock_general_suggestions(user_input)
    
    def _get_general_conversation_system_prompt(self) -> str:
        """Get the system prompt for general conversation assistance."""
        return """You are an intelligent conversation assistant that helps users have engaging, thoughtful discussions. 

For each user input, provide 3-4 different types of suggestions:
1. CURIOUS: Ask thought-provoking follow-up questions
2. EXPLORE: Suggest interesting directions to explore the topic further  
3. CHALLENGE: Offer a different perspective or devil's advocate view (gently)
4. CONNECT: Help connect to broader themes or related topics

Format your response as JSON with this structure:
{
  "suggestions": [
    {"text": "suggestion text", "type": "curious|explore|challenge|connect", "priority": "high|medium|low"}
  ]
}

Keep suggestions conversational, engaging, and designed to create deeper, more interesting dialogue."""
    
    def _build_general_conversation_prompt(self, user_input: str) -> str:
        """Build an enhanced prompt for general conversation suggestions."""
        
        # Analyze conversation context
        context_summary = ""
        if self.conversation_history:
            recent_conversation = " | ".join(self.conversation_history[-5:])
            context_summary = f"Recent conversation flow: {recent_conversation}\n\n"
        
        topics_context = ""
        if self.discussed_topics:
            topics_context = f"Topics already discussed: {', '.join(list(self.discussed_topics)[:5])}\n\n"
        
        document_context = ""
        if self.context_documents:
            document_context = f"Available context from documents:\n{self.context_documents[:1000]}\n\n"
        
        prompt = f"""
{context_summary}{topics_context}{document_context}Current statement: "{user_input}"

Please provide engaging conversation suggestions that will help create a more interactive and thoughtful discussion. Consider:
- What interesting questions could explore this topic deeper?
- What different angles or perspectives haven't been considered?
- How can we connect this to broader themes or related ideas?
- What would make the conversation more intellectually stimulating?

Avoid repeating topics already discussed extensively. Be creative and thought-provoking.
"""
        return prompt
    
    def _parse_enhanced_suggestions(self, suggestions_text: str) -> List[Dict[str, Any]]:
        """Parse enhanced AI response with different suggestion types."""
        try:
            # Try to parse as JSON first
            data = json.loads(suggestions_text)
            if isinstance(data, dict) and 'suggestions' in data:
                return data['suggestions']
        except json.JSONDecodeError:
            pass
        
        # Fallback to text parsing
        suggestions = []
        lines = suggestions_text.split('\n')
        
        current_type = 'general'
        for line in lines:
            line = line.strip()
            
            # Detect suggestion type from keywords
            if any(keyword in line.lower() for keyword in ['curious', 'question', 'ask']):
                current_type = 'curious'
            elif any(keyword in line.lower() for keyword in ['explore', 'investigate', 'dig']):
                current_type = 'explore'
            elif any(keyword in line.lower() for keyword in ['challenge', 'alternative', 'different']):
                current_type = 'challenge'
            elif any(keyword in line.lower() for keyword in ['connect', 'relate', 'broader']):
                current_type = 'connect'
            
            if line and (line.startswith('•') or line.startswith('-') or line.startswith('*') or line.startswith('1.') or line.startswith('2.') or line.startswith('3.') or line.startswith('4.')):
                suggestion = re.sub(r'^[•\-*\d\.]\s*', '', line).strip()
                if suggestion:
                    suggestions.append({
                        'text': suggestion,
                        'type': current_type,
                        'priority': 'medium'
                    })
        
        return suggestions[:4]  # Return max 4 suggestions
    
    def _generate_topic_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Generate suggestions for new conversation topics."""
        if not self.client:
            return self._generate_mock_topic_suggestions()
        
        try:
            # Avoid recently discussed topics
            avoided_topics = ", ".join(list(self.discussed_topics)[-5:]) if self.discussed_topics else "none"
            
            prompt = f"""
Based on the current discussion: "{user_input}"

Suggest 2-3 interesting related topics that could naturally emerge from this conversation. 
Avoid these recently discussed topics: {avoided_topics}

Focus on topics that would be:
- Intellectually engaging
- Naturally connected to what was just said
- Likely to generate good discussion

Format as a simple list of topic suggestions.
"""
            
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a conversation facilitator who suggests interesting discussion topics."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.8
            )
            
            topics_text = response.choices[0].message.content.strip()
            topics = []
            
            for line in topics_text.split('\n'):
                line = line.strip()
                if line and (line.startswith('-') or line.startswith('•') or line.startswith('*')):
                    topic = line.lstrip('-•*').strip()
                    if topic:
                        topics.append({
                            'text': f"What if we talked about: {topic}",
                            'type': 'topic_suggestion',
                            'priority': 'low'
                        })
            
            return topics[:3]
            
        except Exception as e:
            logger.error(f"Error generating topic suggestions: {e}")
            return self._generate_mock_topic_suggestions()
    
    def _provide_contextual_facts(self, user_input: str) -> List[Dict[str, Any]]:
        """Provide relevant facts and information about topics mentioned in the conversation."""
        try:
            # Build context from recent conversation 
            conversation_context = user_input
            if self.conversation_history:
                recent_context = " ".join(self.conversation_history[-3:])
                conversation_context = f"{recent_context} {user_input}"
            
            logger.info(f"Providing contextual facts for: {conversation_context[:200]}...")
            
            # Extract topics of interest from the conversation
            topics = self._extract_topics_of_interest(conversation_context)
            logger.info(f"Identified topics: {topics}")
            
            contextual_facts = []
            for topic in topics:
                # Check if we've already provided facts about this topic recently
                if not self._already_provided_facts_for(topic):
                    logger.info(f"Gathering facts about: {topic}")
                    facts = self._gather_topic_facts(topic)
                    if facts:
                        contextual_facts.extend(facts)
                        # Mark this topic as covered
                        self.fact_checks_performed.append({'topic': topic, 'provided': True})
                else:
                    logger.info(f"Already provided facts about: {topic}")
            
            logger.info(f"Returning {len(contextual_facts)} contextual facts")
            return contextual_facts
            
        except Exception as e:
            logger.error(f"Error providing contextual facts: {e}")
            return []
    
    def _extract_topics_of_interest(self, text: str) -> List[str]:
        """Extract topics that would benefit from contextual facts."""
        if not self.client:
            return self._extract_topics_simple(text)
        
        try:
            prompt = f"""
Analyze this conversation and identify specific topics that would benefit from detailed factual information. 

Consider the CONTEXT and RELATIONSHIPS between topics mentioned:

Text: "{text}"

Guidelines:
- If discussing a person + their achievements/statistics, combine them (e.g., "Pelé football goals" not just "goals")
- Focus on specific, researchable topics that add value to the conversation
- Consider the domain/field being discussed (sports, music, science, etc.)
- Look for questions or topics that need detailed answers with statistics or facts

Return a JSON array of contextually-aware topics that would enhance this conversation.
Examples: 
- "Pelé official vs unofficial goals controversy"
- "Kanye West discography and album sales" 
- "Mars exploration missions"
"""
            
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a topic extraction assistant. Return only valid JSON arrays."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.2
            )
            
            result_text = response.choices[0].message.content.strip()
            logger.info(f"AI response for topic extraction: {result_text}")
            
            try:
                topics = json.loads(result_text)
                return topics if isinstance(topics, list) else []
            except json.JSONDecodeError:
                logger.error(f"Failed to parse JSON response: {result_text}")
                return []
                
        except Exception as e:
            logger.error(f"Error extracting topics: {e}")
            return []
    
    def _extract_topics_simple(self, text: str) -> List[str]:
        """Simple keyword-based topic extraction when AI is not available."""
        topics = []
        text_lower = text.lower()
        
        # Look for common patterns
        if any(word in text_lower for word in ['album', 'song', 'music', 'artist']):
            if 'kanye' in text_lower or 'west' in text_lower:
                topics.append("Kanye West discography")
        
        if any(word in text_lower for word in ['mars', 'planet', 'moon']):
            topics.append("Mars facts")
            
        return topics[:3]  # Limit to 3 topics
    
    def _already_provided_facts_for(self, topic: str) -> bool:
        """Check if we've recently provided facts for this topic."""
        for fact_entry in self.fact_checks_performed:
            if isinstance(fact_entry, dict) and fact_entry.get('topic') == topic:
                return True
        return False
    
    def _gather_topic_facts(self, topic: str) -> List[Dict[str, Any]]:
        """Gather relevant facts about a specific topic."""
        try:
            # Search for information about the topic
            search_results = self.fact_checker.search_web(topic, max_results=3)
            instant_answer = self.fact_checker.get_instant_answer(topic)
            
            # Use AI to synthesize interesting facts
            facts = self._synthesize_topic_facts(topic, search_results, instant_answer)
            return facts
            
        except Exception as e:
            logger.error(f"Error gathering facts for {topic}: {e}")
            return []
    
    def _synthesize_topic_facts(self, topic: str, search_results: List[Dict], instant_answer: Optional[Dict]) -> List[Dict[str, Any]]:
        """Use AI to synthesize interesting facts about a topic."""
        if not self.client:
            return self._generate_mock_topic_facts(topic)
        
        try:
            context = f"Topic: {topic}\n\n"
            
            if instant_answer:
                context += f"Quick Answer: {instant_answer['answer']}\n\n"
            
            if search_results:
                context += "Search Results:\n"
                for i, result in enumerate(search_results[:3], 1):
                    context += f"{i}. {result['title']}: {result['snippet']}\n"
            
            prompt = f"""
Based on the information provided, create 2-3 detailed, specific facts about "{topic}".

{context}

IMPORTANT: For sports-related topics, focus on:
- Specific statistics, numbers, and records
- Controversies or debates around the statistics
- Comparisons with other players
- Historical context and significance

Format as JSON array with this structure:
{{
  "statement": "Detailed, specific fact with numbers/context",
  "verification": "informative", 
  "confidence": "high",
  "explanation": "Comprehensive explanation with background and significance",
  "sources": ["source information"]
}}

Provide facts that directly answer questions and add substantial value to the discussion.
"""
            
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful research assistant. Provide accurate, interesting facts."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content.strip()
            logger.info(f"AI synthesized facts: {result_text[:200]}...")
            
            try:
                facts = json.loads(result_text)
                if isinstance(facts, list):
                    return facts
                else:
                    return [facts] if isinstance(facts, dict) else []
            except json.JSONDecodeError:
                # Fallback: create a single fact entry
                return [{
                    'statement': f"Information about {topic}",
                    'verification': 'informative',
                    'confidence': 'medium',
                    'explanation': result_text[:200],
                    'sources': []
                }]
                
        except Exception as e:
            logger.error(f"Error synthesizing facts: {e}")
            return []
    
    def _generate_mock_topic_facts(self, topic: str) -> List[Dict[str, Any]]:
        """Generate mock facts when AI is not available."""
        return [{
            'statement': f"Facts about {topic}",
            'verification': 'informative',
            'confidence': 'low',
            'explanation': f"AI API key required to provide detailed facts about {topic}.",
            'sources': []
        }]

    def _analyze_conversation_flow(self) -> Dict[str, Any]:
        """Analyze the current conversation flow and provide insights."""
        return {
            'depth': self.conversation_depth,
            'topics_covered': len(self.discussed_topics),
            'engagement_level': 'high' if self.conversation_depth > 5 else 'medium' if self.conversation_depth > 2 else 'low',
            'conversation_health': self._assess_conversation_health()
        }
    
    def _assess_conversation_health(self) -> str:
        """Assess the health/quality of the conversation."""
        if len(self.discussed_topics) > 3 and self.conversation_depth > 5:
            return 'very_engaged'
        elif len(self.discussed_topics) > 1 and self.conversation_depth > 3:
            return 'engaged'
        elif self.conversation_depth > 1:
            return 'developing'
        else:
            return 'starting'
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics from text using simple keyword analysis."""
        # Simple topic extraction - could be enhanced with more sophisticated NLP
        topics = []
        
        # Common topic indicators
        topic_patterns = [
            r'\b(about|regarding|concerning)\s+([a-zA-Z\s]+)',
            r'\b(technology|science|politics|culture|art|music|history|philosophy|business)\b',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'  # Proper nouns
        ]
        
        for pattern in topic_patterns:
            matches = re.findall(pattern, text.lower())
            for match in matches:
                topic = match if isinstance(match, str) else match[-1]  # Handle tuple matches
                topic = topic.strip()
                if len(topic) > 2 and topic not in topics:
                    topics.append(topic)
        
        return topics[:3]  # Return up to 3 topics
    
    def _generate_basic_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Generate basic suggestions for non-general meeting types."""
        if not self.client:
            return self._generate_mock_basic_suggestions(user_input)
        
        # Use the original suggestion generation logic
        prompt = self._build_basic_prompt(user_input)
        
        response = self.client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful meeting assistant. Provide 2-3 brief, actionable suggestions."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=config.MAX_TOKENS,
            temperature=config.TEMPERATURE
        )
        
        suggestions_text = response.choices[0].message.content.strip()
        return self._parse_basic_suggestions(suggestions_text)
    
    def _build_basic_prompt(self, user_input: str) -> str:
        """Build basic prompt for non-general conversations."""
        meeting_context = {
            'interview': "This is a job interview. Provide suggestions for answering questions professionally.",
            'office': "This is an office meeting. Provide professional meeting guidance."
        }
        
        context = meeting_context.get(self.meeting_type, "Provide helpful suggestions for this conversation.")
        
        return f"""
{context}

Meeting Context Documents:
{self.context_documents[:2000]}

Current Discussion:
{user_input}

Please provide 2-3 brief, actionable suggestions for responding or continuing the conversation.
Format each suggestion as a bullet point.
"""
    
    def _parse_basic_suggestions(self, suggestions_text: str) -> List[Dict[str, Any]]:
        """Parse basic suggestions format."""
        suggestions = []
        lines = suggestions_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and (line.startswith('•') or line.startswith('-') or line.startswith('*')):
                suggestion = line.lstrip('•-*').strip()
                if suggestion:
                    suggestions.append({
                        'text': suggestion,
                        'type': self.meeting_type,
                        'priority': 'medium'
                    })
        
        return suggestions[:3]
    
    def _generate_mock_general_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Generate mock suggestions for general conversations."""
        input_lower = user_input.lower()
        
        suggestions = []
        
        # Add different types of suggestions based on content
        if any(word in input_lower for word in ['think', 'believe', 'opinion']):
            suggestions.append({
                'text': "Ask them to elaborate on what led them to that perspective",
                'type': 'curious',
                'priority': 'high'
            })
            suggestions.append({
                'text': "Explore alternative viewpoints on this topic",
                'type': 'challenge',
                'priority': 'medium'
            })
        
        if any(word in input_lower for word in ['interesting', 'fascinating', 'cool']):
            suggestions.append({
                'text': "Dive deeper into what makes this particularly compelling",
                'type': 'explore',
                'priority': 'high'
            })
        
        # Default suggestions
        if not suggestions:
            suggestions = [
                {
                    'text': "Ask a thought-provoking follow-up question about their statement",
                    'type': 'curious',
                    'priority': 'medium'
                },
                {
                    'text': "Share a related experience or perspective to build on the conversation",
                    'type': 'connect',
                    'priority': 'medium'
                },
                {
                    'text': "Explore the implications or broader context of what they mentioned",
                    'type': 'explore',
                    'priority': 'medium'
                }
            ]
        
        return suggestions[:3]
    
    def _generate_mock_topic_suggestions(self) -> List[Dict[str, Any]]:
        """Generate mock topic suggestions."""
        mock_topics = [
            "What if we talked about: How technology is changing human relationships",
            "What if we talked about: The most interesting book/movie/show you've experienced recently",
            "What if we talked about: A skill or hobby you'd love to learn"
        ]
        
        return [
            {
                'text': topic,
                'type': 'topic_suggestion',
                'priority': 'low'
            }
            for topic in mock_topics
        ]
    
    def _generate_mock_basic_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Generate mock suggestions for non-general meeting types."""
        mock_suggestions = {
            'interview': [
                "Consider using the STAR method (Situation, Task, Action, Result) in your response",
                "Relate your answer back to the job requirements mentioned in the documents"
            ],
            'office': [
                "Suggest creating an action item with clear ownership and timeline",
                "Ask for clarification on priorities or next steps"
            ]
        }
        
        suggestions = mock_suggestions.get(self.meeting_type, [
            "Ask an open-ended question to keep the conversation flowing",
            "Summarize what you've heard to show active listening"
        ])
        
        return [
            {
                'text': suggestion,
                'type': self.meeting_type,
                'priority': 'medium'
            }
            for suggestion in suggestions
        ]

    # Legacy method for backward compatibility
    def generate_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Legacy method that returns just the suggestions array."""
        result = self.generate_enhanced_suggestions(user_input)
        return result.get('suggestions', [])