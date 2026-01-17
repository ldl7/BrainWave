# BrainWave Platform Architecture

**Document Version:** 1.0  
**Last Updated:** January 14, 2026  
**Authors:** Expert Panel (Cyber Security Expert, Veteran Software Engineer, Child Online Safety Investigator)

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Component Architecture](#component-architecture)
4. [Data Flow Diagrams](#data-flow-diagrams)
5. [API Architecture](#api-architecture)
6. [Database Architecture](#database-architecture)
7. [Authentication & Authorization Flow](#authentication--authorization-flow)
8. [Frontend Architecture](#frontend-architecture)
9. [Deployment Architecture](#deployment-architecture)
10. [External Integrations](#external-integrations)
11. [Security Architecture](#security-architecture)
12. [Identified Architectural Concerns](#identified-architectural-concerns)

---

## Executive Summary

BrainWave is an AI-powered SAT preparation platform designed for students (primarily minors ages 14-18) and their parents. The platform provides:

- **AI Tutoring**: Real-time conversational tutoring via OpenAI GPT-4o-mini
- **SAT Practice Tests**: Categorized question banks with progress tracking
- **Parent Monitoring**: Progress visibility and student linking system
- **Session Management**: Persistent chat history and conversation context

### Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, ReactMarkdown, CSS3 |
| Backend | Python 3.x, Flask, Flask-CORS |
| Database | SQLite (Development/Current), PostgreSQL (Recommended) |
| AI Service | OpenAI GPT-4o-mini API |
| Authentication | JWT (PyJWT) |
| Containerization | Docker, Docker Compose |
| Web Server | Nginx (Production) |

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              BRAINWAVE PLATFORM                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐        ┌─────────────────┐        ┌─────────────────┐ │
│  │     STUDENT     │        │     PARENT      │        │   ADMIN (TBD)   │ │
│  │    (Minor)      │        │   (Guardian)    │        │                 │ │
│  └────────┬────────┘        └────────┬────────┘        └─────────────────┘ │
│           │                          │                                      │
│           ▼                          ▼                                      │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        REACT FRONTEND                                 │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │  │
│  │  │  Auth    │ │  Chat    │ │ Testing  │ │ Profile  │ │ Parent   │   │  │
│  │  │  Forms   │ │Interface │ │  Screen  │ │  View    │ │Dashboard │   │  │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘   │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                    │                                        │
│                                    │ HTTP/REST                              │
│                                    ▼                                        │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                         NGINX (Production)                            │  │
│  │                    Static Files + Reverse Proxy                       │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                    │                                        │
│                                    ▼                                        │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        FLASK BACKEND (app.py)                         │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐        │  │
│  │  │  Auth   │ │  Chat   │ │  Test   │ │Progress │ │ Parent  │        │  │
│  │  │Endpoints│ │Endpoints│ │Endpoints│ │Endpoints│ │Endpoints│        │  │
│  │  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘        │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                     │                              │                        │
│                     ▼                              ▼                        │
│  ┌──────────────────────┐            ┌──────────────────────┐              │
│  │    SQLite Database   │            │    OpenAI API        │              │
│  │    (chat_app.db)     │            │    (GPT-4o-mini)     │              │
│  └──────────────────────┘            └──────────────────────┘              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Component Architecture

### Backend Components (app.py - Monolithic)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            app.py (1,949 lines)                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     CORE INFRASTRUCTURE                              │   │
│  │  • Flask app initialization                                          │   │
│  │  • CORS configuration                                                │   │
│  │  • OpenAI client initialization                                      │   │
│  │  • Database initialization (init_db)                                 │   │
│  │  • In-memory conversation context (defaultdict + deque)              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     AUTHENTICATION MODULE                            │   │
│  │  • hash_password() - SHA-256 (⚠️ CRITICAL: needs bcrypt)            │   │
│  │  • generate_token() - JWT creation                                   │   │
│  │  • verify_token() - JWT validation                                   │   │
│  │  • require_auth() - Authentication decorator                         │   │
│  │  Endpoints: /auth/register, /auth/login                              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     CHAT/SESSION MODULE                              │   │
│  │  • Session CRUD operations                                           │   │
│  │  • Message persistence                                               │   │
│  │  • Welcome message generation                                        │   │
│  │  Endpoints: /chat/sessions, /chat/sessions/<id>,                     │   │
│  │             /chat/sessions/<id>/messages                             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     AI TUTOR MODULE                                  │   │
│  │  • tutor_ask() - Main AI interaction                                 │   │
│  │  • get_hint() - Progressive hint system                              │   │
│  │  • get_solution() - Full solution delivery                           │   │
│  │  • get_practice_problem() - Practice generation                      │   │
│  │  • get_pedagogical_prompt() - Subject-specific prompts               │   │
│  │  • generate_fallback_ai_response() - Offline fallback                │   │
│  │  Endpoints: /tutor/ask, /tutor/hint, /tutor/solution, /tutor/practice│   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     PROGRESS TRACKING MODULE                         │   │
│  │  • record_question_attempt() - Track attempts                        │   │
│  │  • get_student_progress() - Retrieve progress data                   │   │
│  │  • get_session_progress() - Per-session stats                        │   │
│  │  • get_student_progress_for_parent() - Parent access                 │   │
│  │  Endpoints: /progress/record-attempt, /progress/student,             │   │
│  │             /progress/session/<id>, /progress/parent/<id>            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     SAT TESTING MODULE                               │   │
│  │  • load_sat_questions() - JSON loader                                │   │
│  │  • get_test_categories() - Category listing                          │   │
│  │  • get_test_questions() - Question retrieval                         │   │
│  │  • submit_test_answer() - Answer validation                          │   │
│  │  • get_wrong_answers() - Review system                               │   │
│  │  Endpoints: /test/categories, /test/questions/<cat>,                 │   │
│  │             /test/submit, /test/wrong-answers                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     USER PROFILE MODULE                              │   │
│  │  • get_user_profile() - Comprehensive profile data                   │   │
│  │  • get_student_code() - Parent linking code                          │   │
│  │  • generate_student_code() - Code generation                         │   │
│  │  Endpoints: /user/profile, /user/student-code                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     PARENT MODULE                                    │   │
│  │  • link_student_by_code() - Establish parent-student link            │   │
│  │  • get_linked_students() - List linked students                      │   │
│  │  • unlink_student() - Remove link                                    │   │
│  │  • get_linked_student_progress() - View child progress               │   │
│  │  Endpoints: /parent/link-student, /parent/students,                  │   │
│  │             /parent/unlink-student/<id>, /parent/student/<id>/progress│  │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Frontend Components (React)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         FRONTEND COMPONENT TREE                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  App (AppWithAuth.js)                                                       │
│  └─ AuthProvider (AuthContext.js)                                          │
│     └─ AppContent                                                           │
│        ├─ AuthScreen (if not authenticated)                                │
│        │  ├─ LoginForm (LoginForm.js)                                      │
│        │  ├─ RegisterForm (RegisterForm.js)                                │
│        │  └─ ChildProgressDashboard (guest parent view)                    │
│        │                                                                    │
│        └─ ChatApp (if authenticated)                                        │
│           ├─ History Sidebar                                                │
│           │  ├─ ViewProgress                                               │
│           │  ├─ ChatHistory (ChatHistory.js)                               │
│           │  └─ Parent Dashboard Button (parent only)                      │
│           │                                                                 │
│           ├─ Main Content Area                                              │
│           │  ├─ Header (branding, user menu)                               │
│           │  ├─ Chat Box (message display)                                 │
│           │  │  └─ MarkdownRenderer                                        │
│           │  └─ Input Container (text, image, mode)                        │
│           │                                                                 │
│           └─ Conditional Screens                                            │
│              ├─ TestingScreen (TestingScreen.js)                           │
│              ├─ UserProfile (UserProfile.js)                               │
│              ├─ ParentDashboard (ParentDashboard.js)                       │
│              ├─ LinkStudentPrompt (LinkStudentPrompt.js)                   │
│              └─ ChildProgressDashboard (ChildProgressDashboard.js)         │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagrams

### 1. User Authentication Flow

```
┌──────────┐    1. POST /auth/register     ┌──────────┐
│  Client  │  ─────────────────────────►   │  Flask   │
│  (React) │   {username, email,           │  Backend │
│          │    password, user_type}       │          │
│          │                               │          │
│          │    2. Hash password           │          │
│          │       (SHA-256) ⚠️            │          │──► SQLite
│          │                               │          │    INSERT users
│          │    3. Generate JWT            │          │
│          │                               │          │
│          │  ◄─────────────────────────   │          │
│          │   {user_id, token,            │          │
└──────────┘    user_type}                 └──────────┘
     │
     │ 4. Store in localStorage
     ▼
┌────────────────┐
│ localStorage:  │
│ • auth_token   │
│ • user_data    │
└────────────────┘
```

### 2. AI Tutoring Flow

```
┌──────────┐    1. POST /tutor/ask         ┌──────────┐
│  Client  │  ─────────────────────────►   │  Flask   │
│  (React) │   {question, image?,          │  Backend │
│          │    subject, session_id}       │          │
│          │                               │          │
│          │    2. Optional: Verify JWT    │          │
│          │       (if auth header present)│          │
│          │                               │          │
│          │    3. Build pedagogical       │          │
│          │       prompt based on subject │          │
│          │                               │          │
│          │    4. Retrieve conversation   │          │
│          │       context (in-memory)     │          │
│          │                               │          │
│          │                               │          │──► OpenAI API
│          │                               │          │    POST /chat/completions
│          │                               │          │    {model: gpt-4o-mini,
│          │                               │          │     messages: [...]}
│          │                               │          │
│          │    5. Store Q&A in DB         │          │──► SQLite
│          │                               │          │    INSERT messages
│          │                               │          │
│          │    6. Update context cache    │          │
│          │                               │          │
│          │  ◄─────────────────────────   │          │
│          │   {answer, tokens_used,       │          │
└──────────┘    status: "success"}         └──────────┘
```

### 3. SAT Testing Flow

```
┌──────────┐    1. GET /test/categories    ┌──────────┐
│  Client  │  ─────────────────────────►   │  Flask   │──► sat_questions.json
│          │                               │          │    load_sat_questions()
│          │  ◄─────────────────────────   │          │
│          │   {categories: [...]}         │          │
│          │                               │          │
│          │    2. GET /test/questions/:cat│          │
│          │  ─────────────────────────►   │          │──► sat_questions.json
│          │  ◄─────────────────────────   │          │    (filter by category)
│          │   {questions: [...options]}   │          │
│          │                               │          │
│          │    3. POST /test/submit       │          │
│          │  ─────────────────────────►   │          │
│          │   {question_id, category,     │          │
│          │    selected_answer}           │          │
│          │                               │          │
│          │    4. Validate answer         │          │──► sat_questions.json
│          │       against correct_answer  │          │    (lookup answer)
│          │                               │          │
│          │    5. Record attempt          │          │──► SQLite
│          │       Update subject_progress │          │    INSERT sat_test_attempts
│          │                               │          │    UPSERT subject_progress
│          │  ◄─────────────────────────   │          │
│          │   {is_correct, correct_answer,│          │
└──────────┘    explanation}               └──────────┘
```

### 4. Parent-Student Linking Flow

```
┌──────────┐                               ┌──────────┐
│ STUDENT  │    GET /user/student-code     │  Flask   │
│          │  ─────────────────────────►   │          │──► SQLite
│          │                               │          │    SELECT/INSERT
│          │  ◄─────────────────────────   │          │    student_codes
│          │   {student_code: "ABC123..."}│          │
└──────────┘                               │          │
     │                                      │          │
     │ Share code (out-of-band)            │          │
     ▼                                      │          │
┌──────────┐                               │          │
│  PARENT  │    POST /parent/link-student  │          │
│          │  ─────────────────────────►   │          │
│          │   {student_code: "ABC123..."}│          │
│          │                               │          │
│          │    1. Lookup student by code  │          │──► SQLite
│          │    2. Validate not self-link  │          │    SELECT student_codes
│          │    3. Check duplicate link    │          │    SELECT parent_student_links
│          │    4. Create link             │          │    INSERT parent_student_links
│          │                               │          │
│          │  ◄─────────────────────────   │          │
│          │   {student_id, username}      │          │
│          │                               │          │
│          │    GET /parent/student/:id/   │          │
│          │        progress               │          │
│          │  ─────────────────────────►   │          │──► SQLite
│          │                               │          │    Verify link
│          │  ◄─────────────────────────   │          │    SELECT subject_progress
│          │   {subject_progress,          │          │    SELECT sat_test_attempts
│          │    overall_percentage, ...}   │          │
└──────────┘                               └──────────┘
```

---

## API Architecture

### Endpoint Categories

| Category | Base Path | Auth Required | Description |
|----------|-----------|---------------|-------------|
| Authentication | `/auth` | No | User registration and login |
| Chat Sessions | `/chat` | Yes | Session and message management |
| AI Tutor | `/tutor` | **Mixed** ⚠️ | AI interaction (ask=no, hint/solution=yes) |
| Progress | `/progress` | Yes | Progress tracking and retrieval |
| SAT Testing | `/test` | Yes | Test categories, questions, submission |
| User Profile | `/user` | Yes | Profile and student code |
| Parent | `/parent` | Yes | Parent-student linking and monitoring |

### Request/Response Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              REQUEST LIFECYCLE                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  1. INGRESS                                                                 │
│     └─► Flask receives HTTP request                                        │
│         └─► CORS middleware allows all origins ⚠️                          │
│                                                                             │
│  2. AUTHENTICATION (for protected routes)                                   │
│     └─► @require_auth decorator                                            │
│         ├─► Extract Authorization header                                   │
│         ├─► Parse "Bearer <token>"                                         │
│         ├─► jwt.decode() with SECRET_KEY                                   │
│         ├─► Validate expiration                                            │
│         └─► Attach user_id, username to request                            │
│                                                                             │
│  3. VALIDATION (minimal)                                                    │
│     └─► request.get_json()                                                 │
│         └─► Basic field presence checks                                    │
│             └─► No input sanitization ⚠️                                   │
│                                                                             │
│  4. BUSINESS LOGIC                                                          │
│     └─► Direct function execution in endpoint                              │
│         └─► SQLite queries with context manager                            │
│             └─► No connection pooling                                      │
│                                                                             │
│  5. RESPONSE                                                                │
│     └─► jsonify(data), status_code                                         │
│         └─► No response envelope standardization                           │
│                                                                             │
│  6. ERROR HANDLING                                                          │
│     └─► try/except blocks per endpoint                                     │
│         └─► Exposes exception details in response ⚠️                       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Database Architecture

### Entity Relationship Diagram

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                              DATABASE SCHEMA                                  │
├───────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  ┌────────────────────┐         ┌────────────────────┐                       │
│  │       users        │         │      sessions      │                       │
│  ├────────────────────┤         ├────────────────────┤                       │
│  │ id (PK)            │◄───┐    │ id (PK)            │                       │
│  │ username (UNIQUE)  │    │    │ user_id (FK)───────┼──┐                    │
│  │ email (UNIQUE)     │    │    │ title              │  │                    │
│  │ password_hash      │    │    │ created_at         │  │                    │
│  │ user_type          │    │    └────────────────────┘  │                    │
│  │ created_at         │    │              │             │                    │
│  └────────────────────┘    │              │             │                    │
│           │                │              ▼             │                    │
│           │                │    ┌────────────────────┐  │                    │
│           │                │    │      messages      │  │                    │
│           │                │    ├────────────────────┤  │                    │
│           │                │    │ id (PK)            │  │                    │
│           │                │    │ session_id (FK)────┼──┘                    │
│           │                │    │ user_id (FK)───────┼────────────┐          │
│           │                │    │ question           │            │          │
│           │                │    │ answer             │            │          │
│           │                │    │ subject            │            │          │
│           │                │    │ is_welcome         │            │          │
│           │                │    │ message_type       │            │          │
│           │                │    │ hint_count         │            │          │
│           │                │    │ parent_message_id  │            │          │
│           │                │    │ image_data         │            │          │
│           │                │    │ created_at         │            │          │
│           │                │    └────────────────────┘            │          │
│           │                │                                      │          │
│           ▼                │                                      │          │
│  ┌────────────────────┐    │    ┌────────────────────┐            │          │
│  │   student_codes    │    │    │ question_attempts  │            │          │
│  ├────────────────────┤    │    ├────────────────────┤            │          │
│  │ id (PK)            │    │    │ id (PK)            │            │          │
│  │ user_id (FK/UNQ)───┼────┘    │ user_id (FK)───────┼────────────┘          │
│  │ code (UNIQUE)      │         │ session_id (FK)    │                       │
│  │ created_at         │         │ subject            │                       │
│  └────────────────────┘         │ question           │                       │
│                                 │ answer             │                       │
│           │                     │ is_correct         │                       │
│           │                     │ attempt_number     │                       │
│           ▼                     │ created_at         │                       │
│  ┌────────────────────┐         └────────────────────┘                       │
│  │parent_student_links│                                                      │
│  ├────────────────────┤                                                      │
│  │ id (PK)            │         ┌────────────────────┐                       │
│  │ parent_id (FK)─────┼────┐    │ sat_test_attempts  │                       │
│  │ student_id (FK)────┼────┼──┐ ├────────────────────┤                       │
│  │ created_at         │    │  │ │ id (PK)            │                       │
│  │ UNIQUE(parent,stud)│    │  │ │ user_id (FK)───────┼───────────────┐       │
│  └────────────────────┘    │  │ │ question_id        │               │       │
│                            │  │ │ category           │               │       │
│           ┌────────────────┘  │ │ question_text      │               │       │
│           │                   │ │ selected_answer    │               │       │
│           ▼                   │ │ correct_answer     │               │       │
│  ┌────────────────────┐       │ │ is_correct         │               │       │
│  │  student_progress  │       │ │ explanation        │               │       │
│  ├────────────────────┤       │ │ created_at         │               │       │
│  │ id (PK)            │       │ └────────────────────┘               │       │
│  │ user_id (FK/UNQ)───┼───────┘                                      │       │
│  │ math_total         │         ┌────────────────────┐               │       │
│  │ math_correct       │         │  subject_progress  │               │       │
│  │ reading_total      │         ├────────────────────┤               │       │
│  │ reading_correct    │         │ id (PK)            │               │       │
│  │ grammar_total      │         │ user_id (FK)───────┼───────────────┘       │
│  │ grammar_correct    │         │ category           │                       │
│  │ total_sessions     │         │ total_attempted    │                       │
│  │ last_updated       │         │ total_correct      │                       │
│  └────────────────────┘         │ last_updated       │                       │
│                                 │ UNIQUE(user,cat)   │                       │
│                                 └────────────────────┘                       │
│                                                                               │
│  INDEXES:                                                                    │
│  • idx_question_attempts_user (user_id)                                      │
│  • idx_question_attempts_subject (subject)                                   │
│  • idx_sat_attempts_user (user_id)                                           │
│  • idx_sat_attempts_category (category)                                      │
│                                                                               │
└───────────────────────────────────────────────────────────────────────────────┘
```

---

## Authentication & Authorization Flow

### Token Lifecycle

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           JWT TOKEN LIFECYCLE                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  CREATION (Login/Register)                                                  │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  payload = {                                                         │   │
│  │    'user_id': user_id,                                               │   │
│  │    'username': username,                                             │   │
│  │    'exp': now + 24 hours  ⚠️ (too long for minors)                   │   │
│  │  }                                                                   │   │
│  │  token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  STORAGE (Frontend)                                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  localStorage.setItem('auth_token', token)  ⚠️ (XSS vulnerable)     │   │
│  │  localStorage.setItem('user_data', JSON.stringify(userData))         │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  USAGE (API Requests)                                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  headers: {                                                          │   │
│  │    'Authorization': `Bearer ${token}`,                               │   │
│  │    'X-User-ID': user_id  // Redundant, extracted from token          │   │
│  │  }                                                                   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  VALIDATION (Backend)                                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  @require_auth decorator:                                            │   │
│  │  1. Extract token from Authorization header                          │   │
│  │  2. jwt.decode(token, SECRET_KEY, algorithms=['HS256'])              │   │
│  │  3. Check ExpiredSignatureError                                      │   │
│  │  4. Attach user_id, username to request object                       │   │
│  │  5. ⚠️ No user_type validation in token                              │   │
│  │  6. ⚠️ No token blacklist checking                                   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  TERMINATION                                                                │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  logout() - Client only:                                             │   │
│  │  localStorage.removeItem('auth_token')                               │   │
│  │  localStorage.removeItem('user_data')                                │   │
│  │  ⚠️ Token remains valid until expiration (no revocation)            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### User Type Authorization

| User Type | Can Access | Cannot Access |
|-----------|------------|---------------|
| Student | Chat, Tests, Profile, Progress | Parent Dashboard, Other students' data |
| Parent | Parent Dashboard, Linked students' progress | Student chat content, Unlinked students |

⚠️ **Note:** User type is NOT included in JWT payload, requiring database lookup for authorization decisions.

---

## Frontend Architecture

### State Management

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          FRONTEND STATE FLOW                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     AuthContext (Global State)                       │   │
│  │  ┌─────────────────────────────────────────────────────────────┐    │   │
│  │  │  user: { username, user_id, user_type, has_students, token }│    │   │
│  │  │  token: string                                               │    │   │
│  │  │  loading: boolean                                            │    │   │
│  │  │  isAuthenticated: boolean                                    │    │   │
│  │  └─────────────────────────────────────────────────────────────┘    │   │
│  │  Methods: login(), register(), logout(), getAuthHeaders()           │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     ChatApp (Component State)                        │   │
│  │  ┌─────────────────────────────────────────────────────────────┐    │   │
│  │  │  messages: Array<{role, content, image?, mode?}>            │    │   │
│  │  │  input: string                                               │    │   │
│  │  │  selectedImage: string (base64)                              │    │   │
│  │  │  selectedMode: string                                        │    │   │
│  │  │  currentSessionId: number                                    │    │   │
│  │  │  isLoading: boolean                                          │    │   │
│  │  │  isDarkMode: boolean (synced to localStorage)                │    │   │
│  │  │  showHistory/Progress/Testing/Profile/ParentDashboard: bool  │    │   │
│  │  └─────────────────────────────────────────────────────────────┘    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     TestingScreen (Component State)                  │   │
│  │  ┌─────────────────────────────────────────────────────────────┐    │   │
│  │  │  categories: Array                                           │    │   │
│  │  │  selectedCategory: object                                    │    │   │
│  │  │  questions: Array                                            │    │   │
│  │  │  currentQuestionIndex: number                                │    │   │
│  │  │  selectedAnswer: string                                      │    │   │
│  │  │  showResult: boolean                                         │    │   │
│  │  │  score: { correct, total }                                   │    │   │
│  │  └─────────────────────────────────────────────────────────────┘    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### File Organization (Current)

```
frontend/src/
├── App.js                  # Standalone demo (not used in production)
├── AppWithAuth.js          # Main application with authentication ✓
├── AuthContext.js          # Authentication context provider ✓
├── ChatHistory.js          # Session list component ✓
├── ChildProgressDashboard.js/css
├── LinkStudentPrompt.js/css
├── LoginForm.js/css        # Login UI ✓
├── RegisterForm.js/css     # Registration UI ✓
├── ParentDashboard.js/css  # Parent monitoring view ✓
├── TestingScreen.js/css    # SAT practice tests ✓
├── UserProfile.js/css      # Student profile view ✓
├── ViewProgress.js         # Progress navigation
├── TinyCircles.js          # UI component
├── MarkdownRenderer.test.js
├── App.css                 # Main styles (43KB - very large)
├── index.js                # Entry point
└── bw_logo.png             # Logo asset
```

---

## Deployment Architecture

### Docker Configuration

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DOCKER DEPLOYMENT                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  docker-compose.yml (Development)                                           │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                                                                      │   │
│  │  ┌──────────────────┐      ┌──────────────────┐                     │   │
│  │  │    frontend      │      │     backend      │                     │   │
│  │  │    (nginx)       │      │     (flask)      │                     │   │
│  │  ├──────────────────┤      ├──────────────────┤                     │   │
│  │  │ Port: 80         │      │ Port: 5000       │                     │   │
│  │  │ Build: multi-stg │◄────►│ Build: python    │                     │   │
│  │  │ Serves: static   │      │ Debug: ON ⚠️     │                     │   │
│  │  │ Proxy: /api→5000 │      │ Hot reload: ON   │                     │   │
│  │  └──────────────────┘      └──────────────────┘                     │   │
│  │                                    │                                 │   │
│  │                                    ▼                                 │   │
│  │                          ┌──────────────────┐                       │   │
│  │                          │  Volume: data/   │                       │   │
│  │                          │  chat_app.db     │                       │   │
│  │                          └──────────────────┘                       │   │
│  │                                                                      │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  docker-compose.prod.yml (Production)                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  + SSL/TLS profile (optional)                                        │   │
│  │  + Certbot container for Let's Encrypt                               │   │
│  │  ⚠️ Still uses debug mode in backend                                 │   │
│  │  ⚠️ No health checks on API functionality                            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Network Topology

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│   INTERNET                                                                   │
│       │                                                                      │
│       ▼                                                                      │
│   ┌───────────────────────────────────────────────────────────────┐         │
│   │              NGINX (Port 80/443)                               │         │
│   │  ┌─────────────────────────────────────────────────────────┐  │         │
│   │  │  location / → serve /usr/share/nginx/html (React build) │  │         │
│   │  │  location /api → proxy_pass http://backend:5000         │  │         │
│   │  │  ⚠️ CORS headers set here AND in Flask                   │  │         │
│   │  └─────────────────────────────────────────────────────────┘  │         │
│   └───────────────────────────────────────────────────────────────┘         │
│                        │                                                     │
│                        ▼                                                     │
│   ┌───────────────────────────────────────────────────────────────┐         │
│   │              FLASK BACKEND (Port 5000, internal)               │         │
│   │  ⚠️ Exposed to 0.0.0.0 (all interfaces)                        │         │
│   │  ⚠️ Debug mode enabled                                          │         │
│   └───────────────────────────────────────────────────────────────┘         │
│                        │                                                     │
│              ┌─────────┴─────────┐                                          │
│              ▼                   ▼                                          │
│   ┌────────────────────┐   ┌────────────────────┐                          │
│   │  SQLite (file)     │   │  OpenAI API        │                          │
│   │  ./data/chat_app.db│   │  api.openai.com    │                          │
│   └────────────────────┘   └────────────────────┘                          │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## External Integrations

### OpenAI API Integration

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          OPENAI INTEGRATION                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Configuration:                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  Model: gpt-4o-mini                                                  │   │
│  │  Max Tokens: 300-1000 (varies by endpoint)                           │   │
│  │  Temperature: 0.7-0.8                                                │   │
│  │  API Key Source: OPENAI_API_KEY env var                              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  Usage Points:                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  1. /tutor/ask        - Main tutoring (text + optional image)       │   │
│  │  2. /tutor/hint       - Hint generation (max_tokens: 300)           │   │
│  │  3. /tutor/solution   - Full solution (max_tokens: 800)             │   │
│  │  4. /tutor/practice   - Practice problem generation (max_tokens: 400)│  │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  Fallback Behavior:                                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  If OpenAI fails or client is None:                                  │   │
│  │  → generate_fallback_ai_response() provides canned responses         │   │
│  │  → Matched by keywords: math, science, literature, history           │   │
│  │  → tokens_used = 0, fallback_mode = true                             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ⚠️ Data Privacy Concerns:                                                 │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  • Student questions sent to OpenAI without explicit consent        │   │
│  │  • Student images (homework photos) sent to OpenAI                   │   │
│  │  • No Data Processing Agreement disclosure                           │   │
│  │  • No content filtering on responses                                 │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Security Architecture

### Current Security Measures

| Layer | Implementation | Status |
|-------|---------------|--------|
| Transport | HTTP (HTTPS optional via profile) | ⚠️ Incomplete |
| Authentication | JWT tokens, 24hr expiry | ⚠️ Weak |
| Password Storage | SHA-256 (no salt) | ❌ Critical |
| Authorization | Decorator-based per endpoint | ⚠️ Inconsistent |
| Input Validation | Minimal field checks | ❌ Insufficient |
| Rate Limiting | None | ❌ Missing |
| CORS | Allow all origins | ❌ Dangerous |
| Session Management | In-memory (non-persistent) | ⚠️ Not scalable |

### Trust Boundaries

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           TRUST BOUNDARIES                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌────────────────────┐                                                     │
│  │    UNTRUSTED       │                                                     │
│  │    (Internet)      │                                                     │
│  │  • Any user input  │                                                     │
│  │  • Image uploads   │                                                     │
│  │  • Query params    │                                                     │
│  └─────────┬──────────┘                                                     │
│            │                                                                │
│            ▼ [TRUST BOUNDARY 1: INPUT VALIDATION] ⚠️ WEAK                  │
│  ┌────────────────────┐                                                     │
│  │   SEMI-TRUSTED     │                                                     │
│  │   (Nginx/Flask)    │                                                     │
│  │  • Request routing │                                                     │
│  │  • CORS handling   │                                                     │
│  └─────────┬──────────┘                                                     │
│            │                                                                │
│            ▼ [TRUST BOUNDARY 2: AUTHENTICATION] ⚠️ GAPS                    │
│  ┌────────────────────┐                                                     │
│  │    TRUSTED         │                                                     │
│  │   (Authenticated)  │                                                     │
│  │  • User sessions   │                                                     │
│  │  • API access      │                                                     │
│  └─────────┬──────────┘                                                     │
│            │                                                                │
│            ▼ [TRUST BOUNDARY 3: AUTHORIZATION] ⚠️ INCOMPLETE               │
│  ┌────────────────────┐                                                     │
│  │   HIGHLY TRUSTED   │                                                     │
│  │  • Parent access   │                                                     │
│  │  • Student data    │                                                     │
│  └─────────┬──────────┘                                                     │
│            │                                                                │
│            ▼ [TRUST BOUNDARY 4: DATA STORAGE]                              │
│  ┌────────────────────┐                                                     │
│  │    INTERNAL        │                                                     │
│  │  • SQLite DB       │ ⚠️ No encryption at rest                           │
│  │  • Conversation    │ ⚠️ In-memory only                                  │
│  │    context         │                                                     │
│  └────────────────────┘                                                     │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Identified Architectural Concerns

### Critical Issues

| ID | Issue | Impact | Reference |
|----|-------|--------|-----------|
| ARCH-001 | Monolithic 1,949-line app.py | Maintainability, testability | Section 4 |
| ARCH-002 | In-memory conversation context | Data loss, no horizontal scaling | app.py:25 |
| ARCH-003 | Hardcoded API URLs in frontend | Production deployment failure | All frontend files |
| ARCH-004 | No database migration system | Schema change risk | init_db() |
| ARCH-005 | Mixed auth requirements | Security vulnerability | /tutor/ask |

### Recommended Target Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      RECOMMENDED ARCHITECTURE                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  frontend/src/                     backend/                                 │
│  ├── components/                   ├── app/                                 │
│  │   ├── common/                   │   ├── __init__.py                     │
│  │   ├── auth/                     │   ├── config.py                       │
│  │   ├── chat/                     │   ├── extensions.py                   │
│  │   ├── testing/                  │   ├── models/                         │
│  │   └── parent/                   │   │   ├── user.py                     │
│  ├── pages/                        │   │   ├── session.py                  │
│  │   ├── ChatPage.jsx              │   │   └── progress.py                 │
│  │   ├── TestPage.jsx              │   ├── routes/                         │
│  │   └── ProfilePage.jsx           │   │   ├── auth.py                     │
│  ├── hooks/                        │   │   ├── chat.py                     │
│  │   ├── useAuth.js                │   │   ├── tutor.py                    │
│  │   └── useApi.js                 │   │   ├── test.py                     │
│  ├── services/                     │   │   └── parent.py                   │
│  │   └── api.js                    │   ├── services/                       │
│  ├── context/                      │   │   ├── auth_service.py             │
│  │   └── AuthContext.jsx           │   │   ├── openai_service.py           │
│  └── config/                       │   │   └── progress_service.py         │
│      └── api.config.js             │   ├── middleware/                     │
│                                    │   │   ├── auth.py                     │
│  + TypeScript migration            │   │   └── rate_limit.py               │
│  + Redux/Zustand state mgmt        │   └── utils/                          │
│  + React Query for data fetching   │       ├── security.py                 │
│                                    │       └── validators.py               │
│                                    │                                        │
│                                    ├── migrations/                          │
│                                    ├── tests/                               │
│                                    └── requirements.txt (pinned)            │
│                                                                             │
│  Infrastructure:                                                            │
│  ├── PostgreSQL (production database)                                      │
│  ├── Redis (session store, rate limiting, caching)                         │
│  ├── Gunicorn (WSGI server)                                                │
│  ├── Nginx (reverse proxy, SSL termination)                                │
│  └── Docker Compose (orchestration)                                        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Appendix A: File-to-Module Mapping

| Current File | Proposed Module | Responsibility |
|-------------|-----------------|----------------|
| app.py (1-50) | app/__init__.py | App factory, initialization |
| app.py (51-195) | app/models/*.py | Database models |
| app.py (196-264) | app/middleware/auth.py | Authentication |
| app.py (268-390) | app/routes/auth.py | Auth endpoints |
| app.py (391-606) | app/routes/chat.py | Session/message endpoints |
| app.py (607-876) | app/services/openai_service.py | AI interaction |
| app.py (877-1147) | app/routes/tutor.py | Tutor endpoints |
| app.py (1149-1440) | app/routes/progress.py | Progress endpoints |
| app.py (1441-1625) | app/routes/test.py | SAT test endpoints |
| app.py (1626-1946) | app/routes/parent.py | Parent endpoints |

---

*This architecture document should be reviewed and updated whenever significant system changes are made.*
