"""
Dual LLM Q&A Agents Module

This module contains the QuestionAgent and AnswerAgent classes that interact
with LLM APIs to generate questions and answers in an iterative session.

Classes:
    QuestionAgent: Generates contextual questions based on conversation history
    AnswerAgent: Provides detailed answers to questions
    
Functions:
    run_qa_session: Orchestrates the question-answer interaction loop
"""

import logging
import os
from typing import Optional, Dict, List
from openai import OpenAI
from src.config import settings

# Configure module logger
logger = logging.getLogger(__name__)


class QuestionAgent:
    """
    Question-generating agent that creates unique, varied questions on a given subject.
    
    The agent maintains a history of previously generated questions to ensure uniqueness
    and varies question styles across a session to create diverse Q&A pairs.
    
    Attributes:
        api_key: OpenAI API key for authentication
        model: The OpenAI model to use (default: "gpt-3.5-turbo")
        client: OpenAI client instance
        previous_questions: Set of previously generated questions for uniqueness tracking
    """
    
    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        """
        Initialize the QuestionAgent.
        
        Args:
            api_key: OpenAI API key
            model: Model name to use for question generation
            
        Raises:
            ValueError: If api_key is empty or None
        """
        if not api_key or not api_key.strip():
            raise ValueError("API key cannot be empty")
        
        self.api_key = api_key
        self.model = model if model != "llama-3.3-70b-versatile" else settings.model_name
        # Use Groq API (OpenAI-compatible)
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        self.previous_questions = set()
        
        logger.info(f"QuestionAgent initialized with Groq model: {self.model}")
    
    def generate_question(
        self, 
        subject: str, 
        difficulty: str = "medium", 
        pair_number: int = 1
    ) -> str:
        """
        Generate a unique question about the given subject.
        
        Args:
            subject: The topic for the question
            difficulty: Difficulty level ("easy", "medium", or "hard")
            pair_number: Current iteration number (used for variation)
            
        Returns:
            A unique question string
            
        Raises:
            ValueError: If subject is empty
            Exception: If OpenAI API call fails
        """
        if not subject or not subject.strip():
            raise ValueError("Subject cannot be empty")
        
        # Determine question style based on pair number for variation
        style_hint = (
            "Ask a conceptual or theoretical question that explores the fundamental ideas."
            if pair_number % 2 == 1
            else "Ask a practical, applied question that focuses on real-world usage or examples."
        )
        
        # Build the prompt
        system_message = (
            f"You are a {difficulty}-level question generator. "
            f"Your task is to create diverse, clear questions about a given subject."
        )
        
        user_message = (
            f"Subject: {subject}\n"
            f"Difficulty: {difficulty}\n"
            f"Question #{pair_number}\n\n"
            f"{style_hint}\n\n"
            f"Generate ONE clear, unambiguous question about this subject. "
            f"Do not include answers, explanations, numbering, or any text before/after the question. "
            f"Return ONLY the question itself."
        )
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                temperature=settings.temperature_question,
                max_tokens=settings.max_tokens_question
            )
            
            question = response.choices[0].message.content.strip()
            
            # Check uniqueness
            if question not in self.previous_questions:
                self.previous_questions.add(question)
                logger.debug(f"Generated question #{pair_number}: {question[:50]}...")
                return question
            else:
                # Question is duplicate, try once more with modified prompt
                logger.warning(f"Duplicate question detected for pair {pair_number}, regenerating...")
                
                user_message_retry = (
                    f"Subject: {subject}\n"
                    f"Difficulty: {difficulty}\n"
                    f"Question #{pair_number} (variation {pair_number + 100})\n\n"
                    f"{style_hint}\n\n"
                    f"Generate a DIFFERENT question about this subject. "
                    f"Make it unique and distinct from previous questions. "
                    f"Return ONLY the question itself."
                )
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_message},
                        {"role": "user", "content": user_message_retry}
                    ],
                    temperature=0.9,
                    max_tokens=settings.max_tokens_question
                )
                
                question = response.choices[0].message.content.strip()
                self.previous_questions.add(question)
                logger.debug(f"Regenerated question #{pair_number}: {question[:50]}...")
                return question
                
        except Exception as e:
            logger.error(f"Error generating question for pair {pair_number}: {str(e)}", exc_info=True)
            raise


class AnswerAgent:
    """
    Answer-generating agent that provides concise, well-structured answers to questions.
    
    The agent takes a question as input and generates a clear, informative answer
    using an LLM.
    
    Attributes:
        api_key: OpenAI API key for authentication
        model: The OpenAI model to use (default: "gpt-3.5-turbo")
        client: OpenAI client instance
    """
    
    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        """
        Initialize the AnswerAgent.
        
        Args:
            api_key: OpenAI API key
            model: Model name to use for answer generation
            
        Raises:
            ValueError: If api_key is empty or None
        """
        if not api_key or not api_key.strip():
            raise ValueError("API key cannot be empty")
        
        self.api_key = api_key
        self.model = model if model != "gpt-3.5-turbo" else settings.model_name
        # Use Groq API (OpenAI-compatible)
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        
        logger.info(f"AnswerAgent initialized with Groq model: {self.model}")
    
    def generate_answer(self, question: str, difficulty: str = "medium") -> str:
        """
        Generate a concise answer to the given question.
        
        Args:
            question: The question to answer
            difficulty: Difficulty level ("easy", "medium", or "hard") to adjust answer complexity
            
        Returns:
            A well-structured answer string
            
        Raises:
            ValueError: If question is empty
            Exception: If OpenAI API call fails
        """
        if not question or not question.strip():
            raise ValueError("Question cannot be empty")
        
        # Adjust answer style based on difficulty
        if difficulty == "easy":
            complexity_hint = "Use simple language and basic explanations suitable for beginners. Include a relatable example."
        elif difficulty == "hard":
            complexity_hint = "Provide a detailed, technical explanation with advanced concepts and nuances. You may include multiple aspects or edge cases."
        else:  # medium
            complexity_hint = "Provide a balanced explanation with moderate detail. You may use a simple example if helpful."
        
        # Build the prompt
        system_message = (
            f"You are a knowledgeable assistant that provides clear, {difficulty}-level answers. "
            f"Your answers are well-structured and directly address the question."
        )
        
        user_message = (
            f"Question: {question}\n\n"
            f"{complexity_hint}\n"
            f"Provide a concise, well-structured answer in 2–4 sentences or a short paragraph. "
            f"Directly address the question. "
            f"Return ONLY the answer text, without numbering or additional commentary."
        )
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                temperature=settings.temperature_answer,
                max_tokens=settings.max_tokens_answer
            )
            
            answer = response.choices[0].message.content.strip()
            logger.debug(f"Generated answer (truncated): {answer[:50]}...")
            return answer
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}", exc_info=True)
            raise


async def run_qa_session(
    subject: str,
    num_pairs: int = 5,
    difficulty: str = "medium",
    api_key: Optional[str] = None
) -> Dict:
    """
    Orchestrate a Q&A session between QuestionAgent and AnswerAgent.
    
    This function runs a loop where QuestionAgent generates questions and AnswerAgent
    provides answers, producing num_pairs of question-answer pairs on the given subject.
    
    Args:
        subject: The topic for the Q&A session
        num_pairs: Number of question-answer pairs to generate (default: 5)
        difficulty: Difficulty level for questions ("easy", "medium", or "hard")
        api_key: OpenAI API key (if None, reads from OPENAI_API_KEY env var)
        
    Returns:
        A dictionary containing:
            - subject: The input subject
            - num_pairs: Actual number of pairs generated
            - pairs: List of dicts with {id, question, answer}
            
    Raises:
        ValueError: If subject is empty or API key is not available
        Exception: If any error occurs during the session
    """
    try:
        # Validate subject
        if not subject or not subject.strip():
            raise ValueError("Subject cannot be empty")
        
        # Get API key from parameter, settings, or environment
        if api_key is None:
            api_key = settings.openai_api_key if hasattr(settings, 'openai_api_key') else os.getenv("OPENAI_API_KEY")
        
        if not api_key or not api_key.strip():
            logger.error("OPENAI_API_KEY is not set")
            raise ValueError("OPENAI_API_KEY is not set")
        
        logger.info(f"Starting Q&A session: subject='{subject}', num_pairs={num_pairs}, difficulty={difficulty}")
        
        # Instantiate agents once
        question_agent = QuestionAgent(api_key=api_key)
        answer_agent = AnswerAgent(api_key=api_key)
        
        # Initialize pairs list
        pairs: List[Dict] = []
        
        # Determine difficulty variation strategy
        difficulty_cycle = ["easy", "medium", "hard"]
        
        # Loop to generate Q&A pairs
        for i in range(1, num_pairs + 1):
            # Determine current difficulty
            if difficulty == "medium":
                # Gradually vary difficulty by cycling through levels
                current_difficulty = difficulty_cycle[(i - 1) % len(difficulty_cycle)]
            else:
                # Keep the specified difficulty for all questions
                current_difficulty = difficulty
            
            logger.info(f"Generating question {i}/{num_pairs} with difficulty: {current_difficulty}")
            
            # Generate question
            question = question_agent.generate_question(
                subject=subject,
                difficulty=current_difficulty,
                pair_number=i
            )
            logger.info(f"Question {i} generated")
            
            # Generate answer with the same difficulty as the question
            answer = answer_agent.generate_answer(question=question, difficulty=current_difficulty)
            logger.info(f"Answer {i} generated")
            
            # Append to pairs
            pairs.append({
                "id": i,
                "question": question,
                "answer": answer
            })
        
        # Construct result
        result = {
            "subject": subject,
            "num_pairs": len(pairs),
            "pairs": pairs
        }
        
        logger.info(f"Q&A session completed successfully: {len(pairs)} pairs generated")
        return result
        
    except Exception as e:
        logger.error(f"Error during Q&A session: {str(e)}", exc_info=True)
        raise
