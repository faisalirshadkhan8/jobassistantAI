# Frontend Integration Requirements (React)
## Job Assistant AI - React Frontend Specification

**Version:** 1.0  
**Last Updated:** December 17, 2025  
**API Base URL:** `http://localhost:8000` (Development) | `https://your-domain.com` (Production)
**Frontend Stack:** React 18 + TypeScript, Vite (recommended) or CRA
**Key Libraries:** React Router, TanStack Query, React Hook Form, Zod, Axios, MUI/Chakra UI

---

## Table of Contents
1. [API Overview](#api-overview)
2. [Functional Requirements](#functional-requirements)
3. [React Architecture](#react-architecture)
4. [Non-Functional Requirements](#non-functional-requirements)
5. [API Endpoints Documentation](#api-endpoints-documentation)
6. [UI/UX Requirements](#uiux-requirements)
7. [Error Handling](#error-handling)
8. [Integration Examples](#integration-examples)

---

## API Overview

### Base Configuration
- **Protocol:** REST API over HTTP/HTTPS
- **Content-Type:** `application/json` (except file uploads: `multipart/form-data`)
- **CORS:** Enabled for all origins in development
- **Rate Limiting:** 
  - Job Analysis: 10 requests/minute
  - Application Generation: 5 requests/hour

### Authentication
Currently **no authentication required** (Phase 1). Future versions will implement JWT-based authentication.

### React Setup
- **Project Init (Vite):**
  - `npm create vite@latest job-assistant-frontend -- --template react-ts`
  - `cd job-assistant-frontend && npm install`
- **Routing:** React Router v6+ for `/analyze` and `/generate`
- **Data Fetching:** TanStack Query for caching, retries, loading states
- **Forms:** React Hook Form + Zod schema validation
- **UI:** MUI or Chakra UI for accessible components
- **State:** Minimal Context for session; prefer server-state with Query

---

## Functional Requirements

### FR-1: Health Check Monitor
**Priority:** Low  
**Description:** Display API health status to users

**Requirements:**
- [ ] Poll `/health` endpoint on app startup
- [ ] Show connection status indicator (green dot = healthy, red = error)
- [ ] Display API version in footer/settings
- [ ] Retry connection if health check fails

---

### FR-2: Job Analysis Feature
**Priority:** High  
**Description:** Allow users to analyze job postings without uploading resume

**Requirements:**
- [ ] Multi-line text area for job description (min 100 characters)
- [ ] Input fields for:
  - Company Name (required)
  - Job Title (required)
  - Location (optional, placeholder: "Lahore, Pakistan")
  - Skills (optional, comma-separated)
- [ ] Character counter showing min 100 chars requirement
- [ ] "Analyze Job" button with loading state
- [ ] Processing time: 15-30 seconds (show progress indicator via Suspense/Skeletons)
- [ ] Display results in structured format:
  - Required technical skills (must-have vs nice-to-have)
  - Required soft skills
  - Experience level
  - Key responsibilities
  - Salary range in PKR
  - Company culture assessment
  - ATS keywords (tags/chips)
  - Red flags/concerns (if any)
  - Overall assessment

**User Flow:**
1. User pastes job description from Rozee.pk/LinkedIn
2. Fills company name, job title
3. Clicks "Analyze Job"
4. Shows loading animation (20-30s)
5. Displays comprehensive analysis

---

### FR-3: Full Application Generation (Text Input)
**Priority:** High  
**Description:** Generate complete application package with resume text

**Requirements:**
- [ ] All fields from FR-2 (job details)
- [ ] Large text area for resume/CV text (min 100 characters)
- [ ] Character counter for resume (min 100 chars)
- [ ] "Generate Application" button with loading state
- [ ] Processing time: 20-35 seconds (show progress with stages using a stepper)
- [ ] Display results in tabbed interface:
  - **Tab 1: Job Analysis** (same as FR-2)
  - **Tab 2: Optimized Resume** (formatted text, copyable)
  - **Tab 3: Cover Letter** (formatted text, copyable, word count displayed)
  - **Tab 4: Similar Jobs** (7 job cards with apply links)

**User Flow:**
1. User enters job details + pastes resume text
2. Clicks "Generate Application"
3. Shows multi-stage progress (Analyzing → Optimizing → Writing → Finding Jobs)
4. Displays all 4 components in tabs

---

### FR-4: Full Application Generation (File Upload)
**Priority:** High  
**Description:** Generate complete application package with resume file upload

**Requirements:**
- [ ] All job detail fields from FR-2
- [ ] File upload component:
  - Accepted formats: PDF, DOCX, TXT
  - Max file size: 10MB
  - Drag-and-drop support
  - File preview (name, size, type)
  - Remove/replace file option
- [ ] Use `FormData` and let browser set `Content-Type` boundaries
- [ ] Client-side validation using Zod and file type checks
- [ ] Same output display as FR-3
- [ ] File validation before upload:
  - Check file extension
  - Check file size
  - Show error if invalid

**User Flow:**
1. User enters job details
2. Uploads resume file (PDF/DOCX/TXT)
3. Previews uploaded file
4. Clicks "Generate Application"
5. Shows progress (File Processing → Analysis → Generation)
6. Displays all 4 components

---

### FR-5: Similar Jobs Display
**Priority:** Medium  
**Description:** Show 5-7 matching job opportunities

**Requirements:**
- [ ] Display as card grid (2-3 columns on desktop, 1 on mobile)
- [ ] Each job card shows:
  - Company name (bold)
  - Job title
  - Location
  - Salary range (PKR format: "PKR 30,000 - 50,000/month")
  - Match reason (why it's relevant)
  - Key requirements (bullet list)
  - "Apply Now" button (opens application link in new tab)
- [ ] Sort by relevance (API provides pre-sorted)
- [ ] Clickable apply links (Rozee.pk/LinkedIn URLs)

---

### FR-6: Export/Copy Functionality
**Priority:** Medium  
**Description:** Allow users to export generated content

**Requirements:**
- [ ] "Copy to Clipboard" button for:
  - Optimized resume
  - Cover letter
  - Job analysis
- [ ] "Download as PDF" button for complete application package
- [ ] "Download as DOCX" for resume and cover letter
- [ ] Success notification after copy/download
- [ ] Preserve formatting in exports
- [ ] Optional: Generate `.docx` using `docx` npm package

---

### FR-7: History/Session Management
**Priority:** Low (Future Enhancement)  
**Description:** Save user's generated applications

**Requirements:**
- [ ] Local storage of last 5 applications
- [ ] "View History" page
- [ ] Re-generate or edit previous applications
- [ ] Clear history option
- [ ] Use `localStorage` keyed by date; add export/import JSON

---

## React Architecture

### Project Structure (Suggested)
```
src/
  app/
    providers.tsx              // QueryClientProvider, ThemeProvider
    routes.tsx                 // Route definitions
  components/
    HealthStatus.tsx
    JobForm.tsx                // Company, title, location, skills, description
    ResumeTabs.tsx             // Text vs File upload
    ResultsTabs.tsx            // Analysis, Resume, Cover, Jobs
    JobCard.tsx
    LoadingOverlay.tsx
    ErrorBanner.tsx
  pages/
    AnalyzeJobPage.tsx
    GenerateApplicationPage.tsx
    HomePage.tsx
  api/
    client.ts                  // axios instance
    endpoints.ts               // functions for API calls
  hooks/
    useAnalyzeJob.ts           // TanStack Query mutation
    useGenerateApplication.ts  // TanStack Query mutation
  utils/
    validation.ts              // Zod schemas
  styles/
    theme.ts                   // MUI/Chakra theme
```

### Routing
- `/` Home: overview and quick links
- `/analyze`: job analysis without resume
- `/generate`: full application with text or file

### Forms & Validation
- React Hook Form for form state
- Zod schemas:
  - `jobDescription`: min 100 chars
  - `companyName`, `jobTitle`: min 2 chars
  - File upload: PDF/DOCX/TXT, <= 10MB

### Data Fetching & Caching
- TanStack Query mutations for POST endpoints
- Global `QueryClient` with retry disabled for validation errors
- Cache last successful results for session history

---

## Non-Functional Requirements

### NFR-1: Performance
- [ ] **Initial Load Time:** < 2 seconds (code-splitting routes/components)
- [ ] **API Response Handling:** Skeletons + spinners for 20-35s operations
- [ ] **File Upload:** Support up to 10MB files without timeout
- [ ] **Lazy Loading:** Lazy import tabs with `React.lazy`/`Suspense`
- [ ] **Caching:** TanStack Query cache for last results
- [ ] **Debouncing:** Debounce character counters (300ms)
- [ ] **Memoization:** Use `useMemo`/`useCallback` for heavy lists (similar jobs)

### NFR-2: Responsiveness
- [ ] **Mobile-First Design:** Fully functional on smartphones (320px width)
- [ ] **Tablet Support:** Optimized layout for tablets (768px-1024px)
- [ ] **Desktop Support:** Multi-column layout on desktop (>1024px)
- [ ] **Touch-Friendly:** All buttons min 44x44px
- [ ] **Keyboard Navigation:** All actions accessible via keyboard

### NFR-3: Accessibility (WCAG 2.1 Level AA)
- [ ] **Screen Reader Support:** Proper ARIA labels
- [ ] **Color Contrast:** Minimum 4.5:1 ratio for text
- [ ] **Focus Indicators:** Visible focus states for keyboard navigation
- [ ] **Alt Text:** All images/icons have descriptive alt text
- [ ] **Form Labels:** All inputs properly labeled
- [ ] **Error Announcements:** Errors announced to screen readers

### NFR-4: User Experience
- [ ] **Loading States:** Clear progress indicators for long operations
- [ ] **Progress Stages:** Show current stage (Analyzing → Optimizing → Writing)
- [ ] **Error Recovery:** Clear error messages with retry options
- [ ] **Input Validation:** Real-time feedback on required fields
- [ ] **Confirmation Dialogs:** Confirm before clearing long forms
- [ ] **Auto-Save:** Save draft inputs to local storage
- [ ] **Responsive Feedback:** Immediate visual feedback for all actions
- [ ] **Accessibility-first UI:** Prefer MUI/Chakra components for WCAG compliance

### NFR-5: Security
- [ ] **Input Sanitization:** Prevent XSS attacks in text inputs
- [ ] **File Validation:** Client-side validation before upload
- [ ] **HTTPS Only:** Force HTTPS in production
- [ ] **No Sensitive Data Storage:** Don't store API keys in frontend
- [ ] **Content Security Policy:** Implement CSP headers
- [ ] **Rate Limit Display:** Show remaining requests to user

### NFR-6: Browser Compatibility
- [ ] Chrome 90+ (primary)
- [ ] Firefox 88+
- [ ] Safari 14+
- [ ] Edge 90+
- [ ] Mobile Safari (iOS 14+)
- [ ] Chrome Mobile (Android 10+)
- [ ] Verify through Cypress E2E runs on major browsers (if available)

### NFR-7: Localization (Future)
- [ ] Support for Urdu language
- [ ] RTL (Right-to-Left) layout support
- [ ] Pakistani English terminology
- [ ] Currency formatting (PKR)

---

## API Endpoints Documentation

### 1. Health Check
**Endpoint:** `GET /health`  
**Rate Limit:** None  
**Description:** Check API availability

#### Request
```bash
curl -X GET http://localhost:8000/health
```

#### Response (200 OK)
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-12-17T03:30:00.000Z"
}
```

---

### 2. Job Analysis (No Resume Required)
**Endpoint:** `POST /api/v1/analyze-job`  
**Rate Limit:** 10 requests/minute  
**Content-Type:** `application/json`  
**Description:** Analyze job posting without resume

#### Request Body
```json
{
  "job_description": "Python Developer Intern at Systems Limited...",
  "company_name": "Systems Limited",
  "job_title": "Python Developer Intern",
  "location": "Lahore",
  "skills": "Python, Django, Git"
}
```

**Field Validation:**
- `job_description` (required): Min 100 characters
- `company_name` (required): Min 2 characters
- `job_title` (required): Min 2 characters
- `location` (optional): String
- `skills` (optional): Comma-separated string

#### Request Example
```javascript
const analyzeJob = async (jobData) => {
  const response = await fetch('http://localhost:8000/api/v1/analyze-job', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      job_description: jobData.description,
      company_name: jobData.company,
      job_title: jobData.title,
      location: jobData.location || "",
      skills: jobData.skills || ""
    })
  });
  
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
  }
  
  return await response.json();
};
```

#### Success Response (200 OK)
```json
{
  "success": true,
  "analysis": {
    "job_title": "Python Developer Intern",
    "company_name": "Systems Limited",
    "required_skills": [
      "Python",
      "Django",
      "Git",
      "Data Analysis"
    ],
    "soft_skills": [
      "Communication",
      "Team Collaboration",
      "Problem Solving"
    ],
    "experience_level": "Entry Level (0-1 year)",
    "responsibilities": [
      "Develop Python applications",
      "Collaborate with team",
      "Code reviews"
    ],
    "estimated_salary_range": "PKR 30,000 - 50,000/month",
    "company_culture": "Professional, collaborative environment...",
    "ats_keywords": [
      "Python",
      "Django",
      "Git",
      "Software Development",
      "Internship"
    ],
    "red_flags": [],
    "overall_assessment": "Valuable opportunity for entry-level..."
  },
  "processing_time": 18.45
}
```

#### Error Response (429 Too Many Requests)
```json
{
  "detail": "Rate limit exceeded. Maximum 10 requests per minute. Please try again later."
}
```

#### Error Response (422 Validation Error)
```json
{
  "detail": [
    {
      "loc": ["body", "job_description"],
      "msg": "Job description too short (minimum 100 characters)",
      "type": "value_error"
    }
  ]
}
```

---

### 3. Generate Application Package (Text Input)
**Endpoint:** `POST /api/v1/generate-application`  
**Rate Limit:** 5 requests/hour  
**Content-Type:** `application/json`  
**Description:** Generate complete application with resume text

#### Request Body
```json
{
  "resume_text": "John Doe\nSoftware Engineer\n...",
  "job_description": "Python Developer Intern at Systems Limited...",
  "company_name": "Systems Limited",
  "job_title": "Python Developer Intern",
  "location": "Lahore",
  "skills": "Python, Django, Git"
}
```

**Field Validation:**
- `resume_text` (required): Min 100 characters
- `job_description` (required): Min 100 characters
- `company_name` (required): Min 2 characters
- `job_title` (required): Min 2 characters
- `location` (optional): String
- `skills` (optional): Comma-separated string

#### Request Example
```javascript
const generateApplication = async (formData) => {
  const response = await fetch('http://localhost:8000/api/v1/generate-application', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      resume_text: formData.resume,
      job_description: formData.jobDescription,
      company_name: formData.company,
      job_title: formData.title,
      location: formData.location || "",
      skills: formData.skills || ""
    })
  });
  
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  
  return await response.json();
};
```

#### Success Response (200 OK)
```json
{
  "success": true,
  "application_package": {
    "job_analysis": {
      "job_title": "Python Developer Intern",
      "company_name": "Systems Limited",
      "required_skills": ["Python", "Django", "Git"],
      "soft_skills": ["Communication", "Teamwork"],
      "experience_level": "Entry Level",
      "responsibilities": ["Develop applications", "Code reviews"],
      "estimated_salary_range": "PKR 30,000 - 50,000/month",
      "company_culture": "Professional environment...",
      "ats_keywords": ["Python", "Django", "Git"],
      "red_flags": [],
      "overall_assessment": "Great opportunity..."
    },
    "optimized_resume": "# John Doe\n## Python Developer\n...",
    "cover_letter": "Dear Hiring Manager,\n\nI am excited to apply...",
    "cover_letter_word_count": 276,
    "similar_jobs": [
      {
        "company_name": "Broadstone Technologies",
        "job_title": "Python Developer Intern",
        "match_reason": "Skills align: Python, Django, Flask",
        "requirements": ["Python", "Flask", "APIs"],
        "estimated_salary_range": "PKR 30,000 - 50,000/month",
        "application_link": "https://www.rozee.pk/...",
        "work_environment": "On-site"
      }
    ]
  },
  "processing_time": 26.38,
  "error": null
}
```

---

### 4. Generate Application Package (File Upload)
**Endpoint:** `POST /api/v1/generate-application`  
**Rate Limit:** 5 requests/hour  
**Content-Type:** `multipart/form-data`  
**Description:** Generate complete application with resume file

#### Request (Multipart Form Data)
```javascript
const generateApplicationWithFile = async (formData, file) => {
  const data = new FormData();
  data.append('resume_file', file); // PDF/DOCX/TXT
  data.append('job_description', formData.jobDescription);
  data.append('company_name', formData.company);
  data.append('job_title', formData.title);
  data.append('location', formData.location || "");
  data.append('skills', formData.skills || "");
  
  const response = await fetch('http://localhost:8000/api/v1/generate-application', {
    method: 'POST',
    body: data
    // Do NOT set Content-Type header - browser sets it automatically with boundary
  });
  
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  
  return await response.json();
};
```

#### Form Fields
- `resume_file` (file): PDF, DOCX, or TXT (max 10MB)
- `job_description` (text): Min 100 characters
- `company_name` (text): Required
- `job_title` (text): Required
- `location` (text): Optional
- `skills` (text): Optional

#### Success Response
Same as text input (see above)

#### Error Response (413 Payload Too Large)
```json
{
  "detail": "File too large. Maximum size is 10MB."
}
```

#### Error Response (400 Bad Request)
```json
{
  "detail": "Invalid file format. Only PDF, DOCX, and TXT files are supported."
}
```

---

## UI/UX Requirements

### Color Scheme (Pakistani Market Theme)
```css
:root {
  /* Primary Colors */
  --primary-green: #00A86B;        /* Pakistan flag green */
  --primary-dark: #006B3F;
  --primary-light: #E8F5E9;
  
  /* Accent Colors */
  --accent-gold: #FFD700;          /* Success/premium */
  --accent-blue: #1976D2;          /* Links */
  
  /* Neutral Colors */
  --text-primary: #212121;
  --text-secondary: #757575;
  --background: #FFFFFF;
  --surface: #F5F5F5;
  --border: #E0E0E0;
  
  /* Status Colors */
  --success: #4CAF50;
  --warning: #FF9800;
  --error: #F44336;
  --info: #2196F3;
}
```

### Typography
- **Font Family:** 
  - Primary: Inter, system-ui, sans-serif
  - Monospace: 'Courier New', monospace (for code/technical content)
- **Headings:** 
  - H1: 32px (mobile), 48px (desktop), bold
  - H2: 24px (mobile), 36px (desktop), semi-bold
  - H3: 20px (mobile), 28px (desktop), semi-bold
- **Body Text:** 16px, regular (400)
- **Small Text:** 14px, regular
- **Button Text:** 16px, medium (500)

### Component Library Recommendations
- **React:** Material-UI (MUI), Chakra UI, or Ant Design

### Layout Structure

#### Desktop (>1024px)
```
┌─────────────────────────────────────┐
│          Header/Navbar              │
├─────────────────────────────────────┤
│                                     │
│  Sidebar          Main Content      │
│  (Options)        (Forms/Results)   │
│                                     │
│                                     │
└─────────────────────────────────────┘
```

#### Mobile (<768px)
```
┌─────────────┐
│   Header    │
├─────────────┤
│             │
│   Content   │
│   (Stacked) │
│             │
│             │
└─────────────┘
```

### Key UI Components

#### 1. Job Input Form
- **Layout:** Single column on mobile, two columns on desktop
- **Fields:**
  - Multi-line textarea (job description) - 6 rows
  - Text input (company name)
  - Text input (job title)
  - Text input (location) with placeholder
  - Text input (skills) with tags/chips
- **Validation:** Real-time character count, error states
- **Submit Button:** Full width on mobile, auto width on desktop
- **React:** Implement with React Hook Form + MUI TextFields

#### 2. Resume Input (Tabbed)
- **Tab 1: Text Input**
  - Large textarea (10 rows minimum)
  - Character counter
- **Tab 2: File Upload**
  - Drag-and-drop zone
  - File preview card
  - Upload progress bar
- **React:** Use MUI Tabs + Dropzone, pre-validate extension/size

#### 3. Loading State
- **Spinner:** MUI CircularProgress or Skeleton components
- **Progress Stages:** 
  - Stage 1: Analyzing job (25%)
  - Stage 2: Optimizing resume (50%)
  - Stage 3: Writing cover letter (75%)
  - Stage 4: Finding similar jobs (100%)
- **Time Estimate:** "Processing... This typically takes 20-30 seconds"
- **Cancellation:** Option to cancel request

#### 4. Results Display (Tabbed Interface)
```
┌─────────────────────────────────────┐
│ [Analysis] [Resume] [Cover] [Jobs] │
├─────────────────────────────────────┤
│                                     │
│         Tab Content Here            │
│                                     │
└─────────────────────────────────────┘
```

**Tab 1: Job Analysis**
- Sectioned content with headings
- Tags/chips for skills and keywords
- Salary highlighted with icon
- Red flags in warning box (if any)

**Tab 2: Optimized Resume**
- Formatted text with proper spacing
- Copy button (top right)
- Download as DOCX button
- Preview mode vs edit mode toggle

**Tab 3: Cover Letter**
- Formatted text with paragraph breaks
- Word count badge
- Copy button
- Download as DOCX button
- Professional letterhead template option

**Tab 4: Similar Jobs**
- Card grid (responsive)
- Each card: company, title, salary, apply button
- Filter by location/salary (future)
- **React:** Virtualize lists for performance if >10 cards

#### 5. Error States
- **Network Error:** "Connection failed. Please check your internet."
- **Rate Limit:** "You've reached the limit. Try again in X minutes."
- **Validation Error:** Inline error messages below fields
- **Server Error:** "Something went wrong. Please try again."
- **Retry Button:** Always provide retry option

#### 6. Empty States
- **No Results:** "No similar jobs found. Try adjusting your criteria."
- **No History:** "Your application history will appear here."

---

## Error Handling

### Client-Side Validation
```javascript
const validateJobForm = (data) => {
  const errors = {};
  
  // Job description
  if (!data.job_description || data.job_description.length < 100) {
    errors.job_description = "Job description must be at least 100 characters";
  }
  
  // Company name
  if (!data.company_name || data.company_name.length < 2) {
    errors.company_name = "Company name is required";
  }
  
  // Job title
  if (!data.job_title || data.job_title.length < 2) {
    errors.job_title = "Job title is required";
  }
  
  return {
    isValid: Object.keys(errors).length === 0,
    errors
  };
};

const validateResumeFile = (file) => {
  const maxSize = 10 * 1024 * 1024; // 10MB
  const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'];
  
  if (!file) {
    return { isValid: false, error: "Please select a file" };
  }
  
  if (file.size > maxSize) {
    return { isValid: false, error: "File size must be less than 10MB" };
  }
  
  if (!allowedTypes.includes(file.type)) {
    return { isValid: false, error: "Only PDF, DOCX, and TXT files are supported" };
  }
  
  return { isValid: true };
};
```

### API Error Handling
```javascript
const handleApiError = (error, response) => {
  // Rate limit error
  if (response?.status === 429) {
    return {
      title: "Rate Limit Exceeded",
      message: "You've made too many requests. Please wait a few minutes and try again.",
      type: "warning",
      retryable: true
    };
  }
  
  // Validation error
  if (response?.status === 422) {
    return {
      title: "Validation Error",
      message: "Please check your input and try again.",
      type: "error",
      retryable: true
    };
  }
  
  // Server error
  if (response?.status >= 500) {
    return {
      title: "Server Error",
      message: "Our servers are having issues. Please try again later.",
      type: "error",
      retryable: true
    };
  }
  
  // Network error
  if (!response) {
    return {
      title: "Connection Error",
      message: "Failed to connect to the server. Check your internet connection.",
      type: "error",
      retryable: true
    };
  }
  
  // Generic error
  return {
    title: "Error",
    message: "Something went wrong. Please try again.",
    type: "error",
    retryable: true
  };
};
```

### User Feedback Messages
```javascript
const userMessages = {
  success: {
    analyze: "Job analyzed successfully! Review the insights below.",
    generate: "Application package generated! Download or copy your documents.",
    copy: "Copied to clipboard!",
    download: "Download started!"
  },
  loading: {
    analyze: "Analyzing job posting... This takes about 15-20 seconds.",
    generate: "Generating your application package... This takes about 20-30 seconds.",
    upload: "Processing your resume file..."
  },
  error: {
    generic: "Oops! Something went wrong. Please try again.",
    network: "Connection lost. Please check your internet.",
    rateLimit: "You've reached the request limit. Please wait before trying again.",
    validation: "Please fix the errors in the form."
  }
};
```

---

## Integration Examples

### React Example (Full Integration)

```jsx
import React, { useState } from 'react';
import axios from 'axios';
import { useMutation } from '@tanstack/react-query';

const API_BASE_URL = 'http://localhost:8000';

const JobAssistantApp = () => {
  const [formData, setFormData] = useState({
    jobDescription: '',
    companyName: '',
    jobTitle: '',
    location: '',
    skills: ''
  });
  
  const [resumeFile, setResumeFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  
  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };
  
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      // Validate file
      const maxSize = 10 * 1024 * 1024; // 10MB
      if (file.size > maxSize) {
        setError('File size must be less than 10MB');
        return;
      }
      setResumeFile(file);
      setError(null);
    }
  };
  
  const generateApplication = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const formDataToSend = new FormData();
      formDataToSend.append('resume_file', resumeFile);
      formDataToSend.append('job_description', formData.jobDescription);
      formDataToSend.append('company_name', formData.companyName);
      formDataToSend.append('job_title', formData.jobTitle);
      formDataToSend.append('location', formData.location);
      formDataToSend.append('skills', formData.skills);
      
      const response = await axios.post(
        `${API_BASE_URL}/api/v1/generate-application`,
        formDataToSend,
        {
          headers: {
            'Content-Type': 'multipart/form-data'
          },
          timeout: 60000 // 60 seconds
        }
      );
      
      setResult(response.data);
    } catch (err) {
      if (err.response?.status === 429) {
        setError('Rate limit exceeded. Please try again later.');
      } else if (err.response?.status === 422) {
        setError('Please check your input fields.');
      } else {
        setError('Failed to generate application. Please try again.');
      }
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="container">
      <h1>Job Application Assistant</h1>
      
      <div className="form-section">
        <textarea
          name="jobDescription"
          placeholder="Paste job description here (min 100 characters)..."
          value={formData.jobDescription}
          onChange={handleInputChange}
          rows={6}
          required
        />
        <small>{formData.jobDescription.length}/100 characters</small>
        
        <input
          type="text"
          name="companyName"
          placeholder="Company Name"
          value={formData.companyName}
          onChange={handleInputChange}
          required
        />
        
        <input
          type="text"
          name="jobTitle"
          placeholder="Job Title"
          value={formData.jobTitle}
          onChange={handleInputChange}
          required
        />
        
        <input
          type="text"
          name="location"
          placeholder="Location (e.g., Lahore)"
          value={formData.location}
          onChange={handleInputChange}
        />
        
        <input
          type="file"
          accept=".pdf,.docx,.txt"
          onChange={handleFileChange}
        />
        {resumeFile && <p>Selected: {resumeFile.name}</p>}
        
        <button
          onClick={generateApplication}
          disabled={loading || !resumeFile}
        >
          {loading ? 'Generating...' : 'Generate Application'}
        </button>
      </div>
      
      {error && <div className="error">{error}</div>}
      
      {loading && (
        <div className="loading">
          <p>Processing... This typically takes 20-30 seconds</p>
          <progress />
        </div>
      )}
      
      {result?.success && (
        <div className="results">
          <div className="tabs">
            <div className="tab-panel">
              <h2>Job Analysis</h2>
              <div>
                <h3>Required Skills</h3>
                <ul>
                  {result.application_package.job_analysis.required_skills.map((skill, i) => (
                    <li key={i}>{skill}</li>
                  ))}
                </ul>
                
                <h3>Salary Range</h3>
                <p>{result.application_package.job_analysis.estimated_salary_range}</p>
              </div>
            </div>
            
            <div className="tab-panel">
              <h2>Cover Letter ({result.application_package.cover_letter_word_count} words)</h2>
              <pre>{result.application_package.cover_letter}</pre>
              <button onClick={() => navigator.clipboard.writeText(result.application_package.cover_letter)}>
                Copy to Clipboard
              </button>
            </div>
            
            <div className="tab-panel">
              <h2>Similar Jobs</h2>
              <div className="job-grid">
                {result.application_package.similar_jobs.map((job, i) => (
                  <div key={i} className="job-card">
                    <h3>{job.job_title}</h3>
                    <p>{job.company_name}</p>
                    <p>{job.estimated_salary_range}</p>
                    <a href={job.application_link} target="_blank" rel="noopener noreferrer">
                      Apply Now
                    </a>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default JobAssistantApp;
```

### Notes
This document focuses on React. Vue and Vanilla JS examples have been removed for clarity.

---

## Testing Checklist

### Functional Testing
- [ ] Health check displays correctly
- [ ] Job analysis with valid input returns results
- [ ] File upload accepts PDF/DOCX/TXT
- [ ] File upload rejects invalid formats
- [ ] File upload rejects files > 10MB
- [ ] Form validation shows errors for missing fields
- [ ] Character counters update in real-time
- [ ] Copy to clipboard works for all sections
- [ ] External job links open in new tabs
- [ ] Rate limiting displays appropriate error message
- [ ] Retry button appears on errors

### UI/UX Testing
- [ ] All buttons have hover states
- [ ] Loading spinners display during API calls
- [ ] Progress indicators show current stage
- [ ] Forms are keyboard accessible
- [ ] Tab navigation works correctly
- [ ] Mobile layout renders properly (320px-768px)
- [ ] Desktop layout uses multi-column (>1024px)
- [ ] Color contrast meets WCAG AA standards
- [ ] Font sizes are readable on all devices
- [ ] Component-level a11y with MUI/Chakra props

### Performance Testing
- [ ] Initial page load < 2 seconds
- [ ] File upload shows progress
- [ ] Large files (8-10MB) upload successfully
- [ ] API timeouts handled gracefully (>60s)
- [ ] Results render progressively (tabs load independently)
- [ ] Route-level code splitting verified

### React Testing
- [ ] Unit tests with Jest + React Testing Library
- [ ] Integration tests for forms and API calls
- [ ] Mock network with MSW
- [ ] E2E tests with Cypress for `/analyze` and `/generate`

### Browser Compatibility Testing
- [ ] Chrome (Windows/Mac/Android)
- [ ] Firefox (Windows/Mac)
- [ ] Safari (Mac/iOS)
- [ ] Edge (Windows)

---

## Deployment Configuration

### Environment Variables (Frontend)
Vite (recommended) uses `VITE_*` prefix.
```bash
# .env.production
VITE_API_BASE_URL=https://your-api-domain.com
VITE_ENVIRONMENT=production
VITE_ENABLE_ANALYTICS=true

# .env.development
VITE_API_BASE_URL=http://localhost:8000
VITE_ENVIRONMENT=development
VITE_ENABLE_ANALYTICS=false
```
CRA uses `REACT_APP_*` prefix.
```bash
# .env.production
REACT_APP_API_BASE_URL=https://your-api-domain.com

# .env.development
REACT_APP_API_BASE_URL=http://localhost:8000
```

### CORS Configuration (Backend Already Configured)
The API already has CORS enabled for all origins in development. For production, update `app.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],  # Specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Future Enhancements

### Phase 2 Features
- [ ] User authentication (JWT)
- [ ] Save application history to database
- [ ] Email notifications when processing completes
- [ ] Resume templates (download formatted resume)
- [ ] A/B testing different cover letter tones
- [ ] Job alert subscriptions
- [ ] LinkedIn integration (auto-fill from profile)
- [ ] Resume score/ATS compatibility checker

### Phase 3 Features
- [ ] Multi-language support (Urdu)
- [ ] Video cover letter generation
- [ ] Interview preparation questions
- [ ] Salary negotiation tips
- [ ] Company research reports
- [ ] Network visualization (who you know at company)

---

## Support & Documentation

### For Developers
- **API Base URL:** Contact backend team for production URL
- **Swagger Docs:** Available at `http://localhost:8000/docs` (development)
- **OpenAPI Spec:** Available at `http://localhost:8000/openapi.json`

### For Designers
- **Figma File:** [To be created]
- **Design System:** [To be created]
- **Brand Guidelines:** Use Pakistani green (#00A86B) as primary color

### Contact
- **Backend Developer:** [Your contact]
- **Project Manager:** [PM contact]
- **Technical Lead:** [Lead contact]

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | Dec 17, 2025 | GitHub Copilot | Initial requirements document |

---

**End of Document**
