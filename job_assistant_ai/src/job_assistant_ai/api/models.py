"""
API Data Models - Pydantic Schemas

Request and response models for Job Assistant AI REST API.
Handles validation, serialization, and documentation.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

from pydantic import BaseModel, Field, field_validator, ConfigDict
from fastapi import UploadFile


# ENUMS

class FileType(str, Enum):
    """Supported resume file formats"""
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"


class JobLevel(str, Enum):
    """Job experience levels in Pakistani market"""
    INTERNSHIP = "internship"
    ENTRY = "entry"  # 0-1 year
    JUNIOR = "junior"  # 1-3 years
    MID = "mid"  # 3-5 years
    SENIOR = "senior"  # 5+ years


# REQUEST MODELS

class JobAnalysisRequest(BaseModel):
    """Request model for job description analysis endpoint"""
    
    job_description: str = Field(
        ...,
        min_length=50,
        max_length=10000,
        description="Full job description text including requirements, responsibilities, and company info"
    )
    company_name: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Name of the hiring company"
    )
    job_title: str = Field(
        ...,
        min_length=3,
        max_length=200,
        description="Job position title"
    )
    location: Optional[str] = Field(
        None,
        max_length=100,
        description="Job location (e.g., 'Lahore', 'Karachi', 'Remote')"
    )
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "job_description": "We are seeking a Senior Python Developer with 3+ years of experience...",
                "company_name": "Arbisoft",
                "job_title": "Senior Python Developer",
                "location": "Lahore"
            }
        }
    )


class ApplicationGenerationRequest(BaseModel):
    """Request model for complete application generation endpoint"""
    
    # Resume can be provided as text or will be uploaded as file
    resume_text: Optional[str] = Field(
        None,
        min_length=100,
        max_length=50000,
        description="Resume content as plain text (if not uploading file)"
    )
    
    job_description: str = Field(
        ...,
        min_length=50,
        max_length=10000,
        description="Full job description text"
    )
    company_name: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Company name"
    )
    job_title: str = Field(
        ...,
        min_length=3,
        max_length=200,
        description="Job title"
    )
    location: Optional[str] = Field(
        None,
        max_length=100,
        description="Job location"
    )
    skills: Optional[str] = Field(
        None,
        max_length=500,
        description="Key skills to emphasize (comma-separated)"
    )
    
    @field_validator('skills')
    @classmethod
    def validate_skills(cls, v: Optional[str]) -> Optional[str]:
        """Ensure skills are comma-separated and not too many"""
        if v:
            skills_list = [s.strip() for s in v.split(',') if s.strip()]
            if len(skills_list) > 20:
                raise ValueError("Maximum 20 skills allowed")
            return ', '.join(skills_list)
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "resume_text": "Muhammad Faisal Irshad\nSoftware Engineer\n...",
                "job_description": "Python Developer Intern at Systems Limited...",
                "company_name": "Systems Limited",
                "job_title": "Python Developer Intern",
                "location": "Lahore",
                "skills": "Python, Django, Git"
            }
        }
    )


# RESPONSE MODELS

class JobAnalysisResponse(BaseModel):
    """Response model for job analysis"""
    
    success: bool = Field(..., description="Whether the analysis was successful")
    analysis: Optional[str] = Field(None, description="Detailed job analysis")
    
    # Extracted information
    required_skills: Optional[List[str]] = Field(None, description="List of required technical skills")
    soft_skills: Optional[List[str]] = Field(None, description="List of required soft skills")
    experience_level: Optional[str] = Field(None, description="Required experience level")
    estimated_salary_range: Optional[str] = Field(None, description="Estimated salary in PKR")
    ats_keywords: Optional[List[str]] = Field(None, description="Keywords for ATS optimization")
    
    processing_time: float = Field(..., description="Processing time in seconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    error: Optional[str] = Field(None, description="Error message if failed")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "analysis": "## Job Analysis for Python Developer Intern at Systems Limited...",
                "required_skills": ["Python", "Django", "Git"],
                "soft_skills": ["Team collaboration", "Communication"],
                "experience_level": "Internship/Entry-level",
                "estimated_salary_range": "PKR 30,000 - 50,000/month",
                "ats_keywords": ["Python", "Django", "Software Development"],
                "processing_time": 5.23,
                "timestamp": "2025-12-17T03:00:00Z",
                "error": None
            }
        }
    )


class SimilarJob(BaseModel):
    """Model for a similar job opportunity"""
    
    company_name: str = Field(..., description="Company name")
    job_title: str = Field(..., description="Position title")
    location: str = Field(..., description="Job location")
    match_reason: str = Field(..., description="Why this job matches candidate's profile")
    estimated_salary: str = Field(..., description="Estimated salary range in PKR")
    work_environment: str = Field(..., description="On-site/Hybrid/Remote")
    application_url: Optional[str] = Field(None, description="Direct application link")
    application_tips: Optional[str] = Field(None, description="Tips for applying")


class ApplicationPackage(BaseModel):
    """Complete job application package"""
    
    optimized_resume: str = Field(..., description="ATS-optimized resume in markdown")
    cover_letter: str = Field(..., description="Personalized cover letter (250-350 words)")
    job_analysis: str = Field(..., description="Detailed job analysis")
    similar_jobs: List[SimilarJob] = Field(default_factory=list, description="5-7 similar job recommendations")
    
    # Metadata
    word_count: int = Field(..., description="Cover letter word count")
    resume_length: int = Field(..., description="Resume character count")


class ApplicationResponse(BaseModel):
    """Response model for complete application generation"""
    
    success: bool = Field(..., description="Whether generation was successful")
    data: Optional[ApplicationPackage] = Field(None, description="Generated application package")
    
    processing_time: float = Field(..., description="Total processing time in seconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    error: Optional[str] = Field(None, description="Error message if failed")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "data": {
                    "optimized_resume": "# Muhammad Faisal Irshad\n...",
                    "cover_letter": "Dear Hiring Manager...",
                    "job_analysis": "## Job Analysis...",
                    "similar_jobs": [
                        {
                            "company_name": "TechHub Connect",
                            "job_title": "Junior Python Developer",
                            "location": "Lahore",
                            "match_reason": "Requires Python and Django skills",
                            "estimated_salary": "PKR 40,000 - 60,000/month",
                            "work_environment": "On-site",
                            "application_url": "https://techhubconnect.com/careers",
                            "application_tips": "Emphasize teamwork skills"
                        }
                    ],
                    "word_count": 299,
                    "resume_length": 1542
                },
                "processing_time": 18.45,
                "timestamp": "2025-12-17T03:00:00Z",
                "error": None
            }
        }
    )


# HEALTH CHECK

class HealthResponse(BaseModel):
    """Health check response"""
    
    status: str = Field(..., description="API status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Current timestamp")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2025-12-17T03:00:00Z"
            }
        }
    )
