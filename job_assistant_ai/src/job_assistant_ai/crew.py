"""
Job Assistant AI Crew

Multi-agent system for automating job application process in Pakistani tech market.
Generates tailored resumes, cover letters, and job recommendations in under 60 seconds.
"""

import logging
import os
import time
from pathlib import Path
from typing import Dict, Any, Optional

from dotenv import load_dotenv
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@CrewBase
class JobAssistantAi:
    """
    Job Assistant AI Crew
    
    A multi-agent system that:
    1. Analyzes job descriptions for Pakistani tech market
    2. Optimizes resumes for ATS systems
    3. Writes culturally-appropriate cover letters (250-350 words)
    4. Finds similar job opportunities using web search
    """

    # AGENT DEFINITIONS
    # Agents are loaded from config/agents.yaml
    
    @agent
    def job_analyzer(self) -> Agent:
        """
        Senior Job Market Analyst specializing in Pakistani tech industry.
        Extracts requirements, estimates PKR salaries, identifies ATS keywords.
        """
        return Agent(
            config=self.agents_config['job_analyzer'],  # type: ignore[index]
            verbose=True
        )

    @agent
    def resume_optimizer(self) -> Agent:
        """
        Professional Resume Writer & ATS Specialist.
        Tailors resumes to job requirements while maintaining honesty.
        """
        return Agent(
            config=self.agents_config['resume_optimizer'],  # type: ignore[index]
            verbose=True
        )

    @agent
    def cover_letter_writer(self) -> Agent:
        """
        Business Communications Specialist for Pakistani corporate culture.
        Writes 250-350 word cover letters with appropriate tone.
        """
        return Agent(
            config=self.agents_config['cover_letter_writer'],  # type: ignore[index]
            verbose=True
        )

    @agent
    def job_finder(self) -> Agent:
        """
        Job Market Intelligence Specialist.
        Searches web for similar opportunities using Serper API.
        """
        # Initialize SerperDevTool for web search
        serper_tool = SerperDevTool()
        
        return Agent(
            config=self.agents_config['job_finder'],  # type: ignore[index]
            tools=[serper_tool],
            verbose=True
        )

    # TASK DEFINITIONS
    # Tasks are loaded from config/tasks.yaml
    
    @task
    def analyze_job_task(self) -> Task:
        """
        Task 1: Analyze job description.
        Outputs: Structured analysis with skills, salary range, ATS keywords.
        """
        return Task(
            config=self.tasks_config['analyze_job_task']  # type: ignore[index]
        )

    @task
    def optimize_resume_task(self) -> Task:
        """
        Task 2: Optimize resume for job requirements.
        Depends on: analyze_job_task
        Outputs: ATS-optimized resume in markdown.
        """
        return Task(
            config=self.tasks_config['optimize_resume_task']  # type: ignore[index]
        )

    @task
    def write_cover_letter_task(self) -> Task:
        """
        Task 3: Write cover letter (250-350 words).
        Depends on: analyze_job_task, optimize_resume_task
        Outputs: Professional cover letter with word count.
        """
        return Task(
            config=self.tasks_config['write_cover_letter_task']  # type: ignore[index]
        )

    @task
    def find_similar_jobs_task(self) -> Task:
        """
        Task 4: Find 5-7 similar job opportunities.
        Depends on: all previous tasks
        Outputs: Curated job recommendations with application tips.
        """
        return Task(
            config=self.tasks_config['find_similar_jobs_task']  # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        """
        Creates the Job Assistant AI crew with sequential workflow.
        
        Workflow:
        1. Analyze job → 2. Optimize resume → 3. Write cover letter → 4. Find similar jobs
        """
        logger.info("Initializing Job Assistant AI Crew")
        
        return Crew(
            agents=self.agents,  # Auto-created by @agent decorator
            tasks=self.tasks,    # Auto-created by @task decorator
            process=Process.sequential,  # Execute tasks one after another
            verbose=True
        )

    def kickoff_with_validation(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute crew with input validation and comprehensive error handling.
        
        Args:
            inputs: Dictionary containing:
                - resume_text (str): Extracted resume text
                - job_description (str): Job posting text
                - company_name (str): Company name
                - job_title (str): Position title
                - location (str, optional): Preferred location (default: Lahore)
                - skills (str, optional): Comma-separated key skills
        
        Returns:
            Dictionary with:
                - success (bool): Whether execution succeeded
                - data (dict): Results from all agents if successful
                - processing_time (float): Total execution time in seconds
                - error (str): Error message if failed
        
        Example:
            >>> crew = JobAssistantAi()
            >>> result = crew.kickoff_with_validation({
            ...     'resume_text': '...',
            ...     'job_description': '...',
            ...     'company_name': 'Arbisoft',
            ...     'job_title': 'Software Engineer'
            ... })
            >>> print(result['success'])
            True
        """
        # Validate required inputs
        required_fields = ['resume_text', 'job_description', 'company_name', 'job_title']
        
        logger.info("Validating inputs...")
        for field in required_fields:
            if field not in inputs or not inputs[field]:
                error_msg = f"Missing required field: {field}"
                logger.error(error_msg)
                return {
                    'success': False,
                    'data': None,
                    'processing_time': 0.0,
                    'error': error_msg
                }
        
        # Validate minimum content length
        if len(inputs['resume_text']) < 100:
            error_msg = "Resume text too short (minimum 100 characters)"
            logger.error(error_msg)
            return {
                'success': False,
                'data': None,
                'processing_time': 0.0,
                'error': error_msg
            }
        
        if len(inputs['job_description']) < 100:
            error_msg = "Job description too short (minimum 100 characters)"
            logger.error(error_msg)
            return {
                'success': False,
                'data': None,
                'processing_time': 0.0,
                'error': error_msg
            }
        
        # Set defaults for optional fields
        inputs.setdefault('location', 'Lahore')
        inputs.setdefault('skills', 'Not specified')
        
        # Log execution start
        logger.info(f"Starting job application generation for: {inputs['job_title']} at {inputs['company_name']}")
        logger.info(f"Resume length: {len(inputs['resume_text'])} chars")
        logger.info(f"Job description length: {len(inputs['job_description'])} chars")
        
        start_time = time.time()
        
        try:
            # Execute crew
            logger.info("Executing crew workflow...")
            result = self.crew().kickoff(inputs=inputs)
            
            processing_time = time.time() - start_time
            
            logger.info(f"✓ Crew execution completed successfully in {processing_time:.2f} seconds")
            
            return {
                'success': True,
                'data': result,
                'processing_time': processing_time,
                'error': None
            }
        
        except Exception as e:
            processing_time = time.time() - start_time
            error_msg = f"Crew execution failed: {type(e).__name__}: {str(e)}"
            logger.exception(error_msg)
            
            return {
                'success': False,
                'data': None,
                'processing_time': processing_time,
                'error': error_msg
            }

