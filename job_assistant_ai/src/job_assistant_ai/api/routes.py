"""
API Routes - Job Assistant AI Endpoints

Implements REST API endpoints for job application generation:
- POST /api/v1/analyze-job: Analyze job description
- POST /api/v1/generate-application: Generate complete application package
"""

import asyncio
import logging
import time
import re
from typing import Optional

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, status
from fastapi.responses import JSONResponse

from job_assistant_ai.api.models import (
    JobAnalysisRequest,
    JobAnalysisResponse,
    ApplicationGenerationRequest,
    ApplicationResponse,
    ApplicationPackage,
    SimilarJob
)
from job_assistant_ai.crew import JobAssistantAi
from job_assistant_ai.tools.resume_parser import parse_resume_file


logger = logging.getLogger(__name__)
router = APIRouter()


# HELPER FUNCTIONS

def extract_analysis_fields(analysis_text: str) -> dict:
    """
    Extract structured fields from job analysis text
    
    Returns:
        dict with required_skills, soft_skills, experience_level, salary_range, ats_keywords
    """
    result = {
        "required_skills": [],
        "soft_skills": [],
        "experience_level": None,
        "estimated_salary_range": None,
        "ats_keywords": []
    }
    
    # Extract required skills (look for technical skills section)
    tech_skills_match = re.search(
        r'(?:Technical Skills|Required.*Skills|Must.*Have).*?:\s*\n(.*?)(?=\n\n|##|\Z)',
        analysis_text,
        re.DOTALL | re.IGNORECASE
    )
    if tech_skills_match:
        skills_text = tech_skills_match.group(1)
        # Extract bullet points or comma-separated skills
        skills = re.findall(r'[-•]\s*([^\n]+)', skills_text)
        if not skills:
            skills = [s.strip() for s in skills_text.split(',') if s.strip()]
        result["required_skills"] = [s.strip() for s in skills[:10]]  # Limit to 10
    
    # Extract soft skills
    soft_skills_match = re.search(
        r'(?:Soft Skills|Communication|Cultural Fit).*?:\s*\n(.*?)(?=\n\n|##|\Z)',
        analysis_text,
        re.DOTALL | re.IGNORECASE
    )
    if soft_skills_match:
        skills_text = soft_skills_match.group(1)
        skills = re.findall(r'[-•]\s*([^\n]+)', skills_text)
        result["soft_skills"] = [s.strip() for s in skills[:5]]  # Limit to 5
    
    # Extract experience level
    exp_match = re.search(
        r'(?:Experience Level|Experience Required).*?:\s*([^\n]+)',
        analysis_text,
        re.IGNORECASE
    )
    if exp_match:
        result["experience_level"] = exp_match.group(1).strip()
    
    # Extract salary range
    salary_match = re.search(
        r'(?:Salary|Estimated.*Range).*?:\s*(PKR[^\n]+)',
        analysis_text,
        re.IGNORECASE
    )
    if salary_match:
        result["estimated_salary_range"] = salary_match.group(1).strip()
    
    # Extract ATS keywords
    ats_match = re.search(
        r'ATS Keywords.*?:\s*\n(.*?)(?=\n\n|##|\Z)',
        analysis_text,
        re.DOTALL | re.IGNORECASE
    )
    if ats_match:
        keywords_text = ats_match.group(1)
        keywords = re.findall(r'[-•]\s*([^\n,]+)', keywords_text)
        if not keywords:
            keywords = [k.strip() for k in keywords_text.split(',') if k.strip()]
        result["ats_keywords"] = [k.strip() for k in keywords[:15]]  # Limit to 15
    
    return result


def parse_similar_jobs(jobs_text: str) -> list[SimilarJob]:
    """
    Parse similar jobs from crew output
    
    Returns:
        List of SimilarJob objects
    """
    jobs = []
    
    # Split by job sections (## 1., ## 2., etc.)
    job_sections = re.split(r'##\s*\d+\.', jobs_text)
    
    for section in job_sections[1:]:  # Skip first empty section
        if not section.strip():
            continue
        
        # Extract job details using regex
        job_data = {
            "company_name": "",
            "job_title": "",
            "location": "Pakistan",
            "match_reason": "",
            "estimated_salary": "",
            "work_environment": "On-site",
            "application_url": None,
            "application_tips": None
        }
        
        # Extract title and company (format: "Title - Company, Location")
        title_match = re.match(r'([^-]+)-\s*([^,]+),\s*([^\n]+)', section)
        if title_match:
            job_data["job_title"] = title_match.group(1).strip()
            job_data["company_name"] = title_match.group(2).strip()
            job_data["location"] = title_match.group(3).strip()
        
        # Extract match reason
        match_reason = re.search(r'\*\*Why Good Match:\*\*\s*([^\n]+)', section)
        if match_reason:
            job_data["match_reason"] = match_reason.group(1).strip()
        
        # Extract salary
        salary = re.search(r'\*\*Estimated Salary.*?:\*\*\s*(PKR[^\n]+)', section)
        if salary:
            job_data["estimated_salary"] = salary.group(1).strip()
        
        # Extract work environment
        work_env = re.search(r'\*\*Work Environment:\*\*\s*([^\n]+)', section)
        if work_env:
            job_data["work_environment"] = work_env.group(1).strip()
        
        # Extract application URL
        url = re.search(r'\*\*How to Apply:\*\*\s*\[([^\]]+)\]\(([^\)]+)\)', section)
        if url:
            job_data["application_url"] = url.group(2).strip()
        
        # Extract application tips
        tips = re.search(r'\*\*Application Tips:\*\*\s*([^\n]+)', section)
        if tips:
            job_data["application_tips"] = tips.group(1).strip()
        
        # Only add if we have minimum required fields
        if job_data["company_name"] and job_data["job_title"]:
            try:
                jobs.append(SimilarJob(**job_data))
            except Exception as e:
                logger.warning(f"Failed to parse job: {e}")
                continue
    
    return jobs[:7]  # Limit to 7 jobs


def extract_word_count(text: str) -> int:
    """Extract word count from text, looking for '--- Word Count: X words' pattern"""
    match = re.search(r'---\s*Word Count:\s*(\d+)\s*words?', text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    # Fallback: count words manually
    return len(text.split())


# API ENDPOINTS

@router.post("/analyze-job", response_model=JobAnalysisResponse)
async def analyze_job(request: JobAnalysisRequest):
    """
    **Analyze Job Description**
    
    Extracts key information from a job posting:
    - Required technical skills (must-have vs nice-to-have)
    - Soft skills and cultural fit indicators
    - Experience level required
    - Estimated salary range in PKR
    - ATS keywords for resume optimization
    - Red flags or concerns
    
    **Processing Time:** ~5-8 seconds
    
    **Rate Limit:** 10 requests/minute
    """
    start_time = time.time()
    
    try:
        logger.info(f"Analyzing job: {request.job_title} at {request.company_name}")
        
        # Initialize crew
        crew = JobAssistantAi()
        
        # Prepare inputs for crew (only job analyzer task)
        # Use minimal dummy resume to pass validation (100 char minimum)
        dummy_resume = "Dummy resume for analysis only. " * 5  # 165 chars
        inputs = {
            'resume_text': dummy_resume,
            'job_description': request.job_description,
            'company_name': request.company_name,
            'job_title': request.job_title,
            'location': request.location or "",
            'skills': ""
        }
        
        # Run crew in thread pool (blocking operation)
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            crew.kickoff_with_validation,
            inputs
        )
        
        processing_time = time.time() - start_time
        
        if not result.get('success'):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get('error', 'Job analysis failed')
            )
        
        # Extract analysis from crew output
        raw_output = result.get('data', '')
        if isinstance(raw_output, str):
            analysis_text = raw_output
        else:
            # CrewOutput object - get task outputs
            task_outputs = getattr(raw_output, 'tasks_output', [])
            analysis_text = task_outputs[0].raw if task_outputs else str(raw_output)
        
        # Parse structured fields
        fields = extract_analysis_fields(analysis_text)
        
        logger.info(f"✅ Job analysis completed in {processing_time:.2f}s")
        
        return JobAnalysisResponse(
            success=True,
            analysis=analysis_text,
            required_skills=fields["required_skills"],
            soft_skills=fields["soft_skills"],
            experience_level=fields["experience_level"],
            estimated_salary_range=fields["estimated_salary_range"],
            ats_keywords=fields["ats_keywords"],
            processing_time=processing_time,
            error=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error analyzing job: {e}")
        processing_time = time.time() - start_time
        return JobAnalysisResponse(
            success=False,
            analysis=None,
            processing_time=processing_time,
            error=str(e)
        )


@router.post("/generate-application", response_model=ApplicationResponse)
async def generate_application(
    job_description: str = Form(..., min_length=50, max_length=10000),
    company_name: str = Form(..., min_length=2, max_length=200),
    job_title: str = Form(..., min_length=3, max_length=200),
    location: Optional[str] = Form(None, max_length=100),
    skills: Optional[str] = Form(None, max_length=500),
    resume_text: Optional[str] = Form(None, min_length=100),
    resume_file: Optional[UploadFile] = File(None)
):
    """
    **Generate Complete Job Application Package**
    
    Creates a full application package in under 60 seconds:
    1. **Job Analysis** - Extracts requirements and keywords
    2. **Resume Optimization** - Tailors resume to job with ATS keywords
    3. **Cover Letter** - Writes 250-350 word professional letter
    4. **Similar Jobs** - Finds 5-7 matching opportunities
    
    **Input Options:**
    - Upload resume file (PDF, DOCX, TXT) OR
    - Provide resume as plain text
    
    **Processing Time:** ~20-30 seconds
    
    **Rate Limit:** 5 requests/hour
    """
    start_time = time.time()
    
    try:
        logger.info(f"Generating application for: {job_title} at {company_name}")
        
        # Extract resume text from file or use provided text
        if resume_file:
            logger.info(f"Processing uploaded file: {resume_file.filename}")
            
            # Save uploaded file temporarily
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{resume_file.filename}") as tmp_file:
                content = await resume_file.read()
                tmp_file.write(content)
                tmp_path = tmp_file.name
            
            try:
                # Parse resume file
                parsed_resume = parse_resume_file(tmp_path)
                if not parsed_resume:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Failed to extract text from resume file"
                    )
                resume_text_final = parsed_resume
                logger.info(f"✅ Extracted {len(parsed_resume)} characters from file")
            finally:
                # Cleanup temp file
                os.unlink(tmp_path)
        
        elif resume_text:
            resume_text_final = resume_text
            logger.info(f"Using provided resume text ({len(resume_text)} characters)")
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either resume_file or resume_text must be provided"
            )
        
        # Validate resume length
        if len(resume_text_final) < 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Resume is too short (minimum 100 characters)"
            )
        
        # Initialize crew
        crew = JobAssistantAi()
        
        # Prepare inputs
        inputs = {
            'resume_text': resume_text_final,
            'job_description': job_description,
            'company_name': company_name,
            'job_title': job_title,
            'location': location or "",
            'skills': skills or ""
        }
        
        logger.info("Starting crew workflow...")
        
        # Run crew in thread pool (blocking operation)
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            crew.kickoff_with_validation,
            inputs
        )
        
        processing_time = time.time() - start_time
        
        if not result.get('success'):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get('error', 'Application generation failed')
            )
        
        # Parse crew output
        raw_output = result.get('data', '')
        
        # Extract task outputs
        task_outputs = getattr(raw_output, 'tasks_output', [])
        
        if len(task_outputs) < 4:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Incomplete crew execution - not all tasks completed"
            )
        
        # Extract individual outputs
        job_analysis = task_outputs[0].raw
        optimized_resume = task_outputs[1].raw
        cover_letter = task_outputs[2].raw
        similar_jobs_text = task_outputs[3].raw
        
        # Parse similar jobs
        similar_jobs = parse_similar_jobs(similar_jobs_text)
        
        # Extract word count from cover letter
        word_count = extract_word_count(cover_letter)
        
        # Create application package
        package = ApplicationPackage(
            optimized_resume=optimized_resume,
            cover_letter=cover_letter,
            job_analysis=job_analysis,
            similar_jobs=similar_jobs,
            word_count=word_count,
            resume_length=len(optimized_resume)
        )
        
        logger.info(f"✅ Application generated in {processing_time:.2f}s")
        logger.info(f"   - Cover letter: {word_count} words")
        logger.info(f"   - Similar jobs: {len(similar_jobs)}")
        
        return ApplicationResponse(
            success=True,
            data=package,
            processing_time=processing_time,
            error=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error generating application: {e}")
        processing_time = time.time() - start_time
        return ApplicationResponse(
            success=False,
            data=None,
            processing_time=processing_time,
            error=str(e)
        )
