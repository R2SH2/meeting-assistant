#!/usr/bin/env python3
"""
Simplified Suggestion Engine for Meeting Assistant
Generates contextual suggestions based on meeting type and uploaded documents.
"""

import openai
import json
from typing import List, Dict, Any
from simple_config import config
import logging

logger = logging.getLogger(__name__)

class SimpleSuggestionEngine:
    """Simple suggestion engine for meeting assistance."""
    
    def __init__(self):
        self.client = None
        if config.is_api_key_configured():
            self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        
        self.context_documents = ""
        self.meeting_type = "general"
    
    def set_context(self, documents: str, meeting_type: str):
        """Set the context documents and meeting type."""
        self.context_documents = documents
        self.meeting_type = meeting_type
        logger.info(f"Context set: {len(documents)} characters, meeting type: {meeting_type}")
    
    def generate_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Generate suggestions based on user input and context."""
        if not self.client:
            return self._generate_mock_suggestions(user_input)
        
        try:
            suggestions = self._generate_ai_suggestions(user_input)
            return suggestions
        except Exception as e:
            logger.error(f"Error generating suggestions: {e}")
            return self._generate_mock_suggestions(user_input)
    
    def _generate_ai_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Generate AI-powered suggestions."""
        prompt = self._build_prompt(user_input)
        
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
        return self._parse_suggestions(suggestions_text)
    
    def _build_prompt(self, user_input: str) -> str:
        """Build the prompt for AI suggestions."""
        meeting_context = {
            'interview': "This is a job interview. Provide suggestions for answering questions professionally.",
            'general': "This is a general conversation. Provide helpful discussion suggestions.",
            'office': "This is an office meeting. Provide professional meeting guidance."
        }
        
        context = meeting_context.get(self.meeting_type, meeting_context['general'])
        
        prompt = f"""
{context}

Meeting Context Documents:
{self.context_documents[:2000]}

Current Discussion:
{user_input}

Please provide 2-3 brief, actionable suggestions for responding or continuing the conversation.
Format each suggestion as a bullet point.
"""
        return prompt
    
    def _parse_suggestions(self, suggestions_text: str) -> List[Dict[str, Any]]:
        """Parse AI response into suggestion format."""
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
        
        # If no bullet points found, treat entire response as one suggestion
        if not suggestions and suggestions_text.strip():
            suggestions.append({
                'text': suggestions_text.strip(),
                'type': self.meeting_type,
                'priority': 'medium'
            })
        
        return suggestions[:3]  # Return max 3 suggestions
    
    def _generate_mock_suggestions(self, user_input: str) -> List[Dict[str, Any]]:
        """Generate mock suggestions for testing without API key."""
        mock_suggestions = {
            'interview': [
                "Consider using the STAR method (Situation, Task, Action, Result) in your response",
                "Relate your answer back to the job requirements mentioned in the documents",
                "Ask a thoughtful follow-up question to show your interest"
            ],
            'general': [
                "Ask an open-ended question to keep the conversation flowing",
                "Share a relevant personal experience or insight",
                "Summarize what you've heard to show active listening"
            ],
            'office': [
                "Suggest creating an action item with clear ownership and timeline",
                "Ask for clarification on priorities or next steps",
                "Propose scheduling a follow-up meeting if needed"
            ]
        }
        
        suggestions = mock_suggestions.get(self.meeting_type, mock_suggestions['general'])
        
        return [
            {
                'text': suggestion,
                'type': self.meeting_type,
                'priority': 'medium'
            }
            for suggestion in suggestions[:2]
        ]
