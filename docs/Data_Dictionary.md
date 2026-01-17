# BrainWave Platform Data Dictionary

**Document Version:** 1.0  
**Last Updated:** January 14, 2026  
**Authors:** Expert Panel (Cyber Security Expert, Veteran Software Engineer, Child Online Safety Investigator)  
**Purpose:** Single Source of Truth for Variables, Functions, and APIs

---

## Table of Contents

1. [Backend Functions](#backend-functions)
2. [Backend Global Variables](#backend-global-variables)
3. [API Endpoints Reference](#api-endpoints-reference)
4. [Database Schema](#database-schema)
5. [Frontend Components](#frontend-components)
6. [Frontend Context & Hooks](#frontend-context--hooks)
7. [Configuration Variables](#configuration-variables)
8. [Constants & Enums](#constants--enums)
9. [Identified Duplications](#identified-duplications)
10. [Naming Conventions](#naming-conventions)

---

## Backend Functions

### Core Infrastructure (app.py)

| Function | Location | Parameters | Returns | Description | Security Notes |
|----------|----------|------------|---------|-------------|----------------|
| `init_db()` | app.py:49-194 | None | None | Initializes SQLite database, creates all tables, runs migrations | Contains inline migration logic; should use Alembic |
| `load_dotenv()` | app.py:17 | None | None | Loads environment variables from .env file | Called at module level |

### Authentication Functions (app.py)

| Function | Location | Parameters | Returns | Description | Security Notes |
|----------|----------|------------|---------|-------------|----------------|
| `hash_password(password)` | app.py:196-198 | `password: str` | `str` (hex digest) | Hashes password using SHA-256 | ⚠️ **CRITICAL**: No salt, no key stretching. Replace with bcrypt |
| `generate_token(user_id, username)` | app.py:200-213 | `user_id: int`, `username: str` | `str` (JWT) | Creates JWT token with 24hr expiry | ⚠️ Logs SECRET_KEY prefix. No user_type in payload |
| `verify_token(token)` | app.py:215-232 | `token: str` | `dict` or `None` | Decodes and validates JWT token | Returns payload dict or None on failure |
| `require_auth(f)` | app.py:234-263 | `f: function` | `function` | Decorator requiring Bearer token authentication | Attaches `user_id`, `username` to request object |

### Session Management Functions (app.py)

| Function | Location | Parameters | Returns | Description | Security Notes |
|----------|----------|------------|---------|-------------|----------------|
| `create_session()` | app.py:391-446 | Via request body: `title` | JSON response | Creates new chat session with welcome message | Requires auth |
| `get_sessions()` | app.py:448-474 | None | JSON response | Lists user's chat sessions | Returns only user's own sessions |
| `get_session(session_id)` | app.py:476-500 | `session_id: int` | JSON response | Gets specific session details | Validates ownership |
| `delete_session(session_id)` | app.py:503-544 | `session_id: int` | JSON response | Deletes session, messages, and attempts | Cascading delete |
| `get_session_messages(session_id)` | app.py:546-606 | `session_id: int` | JSON response | Gets all messages for a session | Includes image_data if present |

### AI Tutor Functions (app.py)

| Function | Location | Parameters | Returns | Description | Security Notes |
|----------|----------|------------|---------|-------------|----------------|
| `tutor_ask()` | app.py:607-828 | Via request body: `question`, `image?`, `subject?`, `session_id?`, `wrong_answers_context?` | JSON response | Main AI tutoring endpoint | ⚠️ **No @require_auth** - exposed publicly |
| `generate_fallback_ai_response(question, subject)` | app.py:830-875 | `question: str`, `subject: str` | `str` | Provides canned responses when OpenAI unavailable | Keyword-based matching |
| `get_pedagogical_prompt(subject)` | app.py:877-923 | `subject: str` | `str` | Generates subject-specific system prompts | Supports: math, science, literature |
| `get_current_question_context(session_id, user_id)` | app.py:925-951 | `session_id: int`, `user_id: int` | `dict` or `None` | Retrieves current question for hint/solution | Returns hint_count, has_solution |
| `get_hint()` | app.py:953-1015 | Via request body: `session_id` | JSON response | Provides progressive hint (max 2) | Requires auth |
| `get_solution()` | app.py:1017-1083 | Via request body: `session_id`, `subject?` | JSON response | Provides full solution | Requires 2 hints first for math |
| `get_practice_problem()` | app.py:1085-1147 | Via request body: `session_id`, `subject?` | JSON response | Generates similar practice problem | Requires solution first |

### Progress Tracking Functions (app.py)

| Function | Location | Parameters | Returns | Description | Security Notes |
|----------|----------|------------|---------|-------------|----------------|
| `record_question_attempt()` | app.py:1153-1254 | Via request body: `session_id`, `subject`, `question`, `answer`, `is_correct` | JSON response | Records attempt, updates progress | Requires auth |
| `get_student_progress()` | app.py:1256-1322 | None | JSON response | Gets authenticated user's progress | Calculates percentages |
| `get_session_progress(session_id)` | app.py:1324-1378 | `session_id: int` | JSON response | Gets progress for specific session | Validates ownership |
| `get_student_progress_for_parent(student_id)` | app.py:1380-1438 | `student_id: int` | JSON response | Parent access to student progress | Validates parent-student link |

### SAT Testing Functions (app.py)

| Function | Location | Parameters | Returns | Description | Security Notes |
|----------|----------|------------|---------|-------------|----------------|
| `load_sat_questions()` | app.py:1444-1455 | None | `dict` | Loads questions from sat_questions.json | Returns empty dict on error |
| `generate_student_code()` | app.py:1457-1460 | None | `str` | Generates 12-char alphanumeric code | Uses `secrets.choice()` |
| `get_test_categories()` | app.py:1462-1478 | None | JSON response | Lists available test categories | Requires auth |
| `get_test_questions(category)` | app.py:1480-1506 | `category: str` | JSON response | Gets questions without answers | Requires auth |
| `submit_test_answer()` | app.py:1508-1577 | Via request body: `question_id`, `category`, `selected_answer` | JSON response | Validates answer, records attempt | Updates subject_progress |
| `get_wrong_answers()` | app.py:1579-1623 | Query param: `category?` | JSON response | Gets user's wrong answers | Requires auth |

### User Profile Functions (app.py)

| Function | Location | Parameters | Returns | Description | Security Notes |
|----------|----------|------------|---------|-------------|----------------|
| `get_user_profile()` | app.py:1629-1705 | None | JSON response | Comprehensive profile with progress | Creates student_code if missing |
| `get_student_code()` | app.py:1707-1738 | None | JSON response | Gets or creates student code | Requires auth |

### Parent Functions (app.py)

| Function | Location | Parameters | Returns | Description | Security Notes |
|----------|----------|------------|---------|-------------|----------------|
| `link_student_by_code()` | app.py:1740-1809 | Via request body: `student_code` | JSON response | Links parent to student | Validates not self-link, not duplicate |
| `get_linked_students()` | app.py:1811-1841 | None | JSON response | Lists parent's linked students | Requires auth |
| `unlink_student(student_id)` | app.py:1843-1871 | `student_id: int` | JSON response | Removes parent-student link | Validates link exists |
| `get_linked_student_progress(student_id)` | app.py:1873-1946 | `student_id: int` | JSON response | Detailed progress for linked student | Validates parent-student link |

---

## Backend Global Variables

### Application Configuration (app.py)

| Variable | Location | Type | Default | Description | Security Notes |
|----------|----------|------|---------|-------------|----------------|
| `app` | app.py:19 | `Flask` | - | Flask application instance | - |
| `app.config['SECRET_KEY']` | app.py:21 | `str` | `'dev-secret-key-change-in-production'` | JWT signing key | ⚠️ **CRITICAL**: Insecure default |
| `conversation_context` | app.py:25 | `defaultdict(deque)` | Empty | In-memory conversation store (maxlen=5) | ⚠️ Lost on restart, not scalable |
| `api_key` | app.py:28 | `str` or `None` | From env | OpenAI API key | ⚠️ First 5 chars logged |
| `client` | app.py:32-44 | `OpenAI` or `None` | - | OpenAI client instance | May be None if no valid key |
| `DATABASE` | app.py:47 | `str` | `'chat_app.db'` | SQLite database path | From DATABASE env var |

### Configuration Class (config.py)

| Variable | Location | Type | Default | Description |
|----------|----------|------|---------|-------------|
| `Config.SECRET_KEY` | config.py:13 | `str` | `'dev-secret-key-change-in-production'` | Base secret key |
| `Config.OPENAI_API_KEY` | config.py:14 | `str` | From env | OpenAI API key |
| `Config.DATABASE_URL` | config.py:15 | `str` | `'sqlite:///chat_app.db'` | Database URL |
| `Config.LOG_LEVEL` | config.py:22 | `str` | `'INFO'` | Logging level |
| `GOOGLE_CLOUD_AVAILABLE` | config.py:6-8 | `bool` | Depends | Whether Google Cloud SDK available |

---

## API Endpoints Reference

### Authentication Endpoints

| Method | Endpoint | Auth | Request Body | Response | Status Codes |
|--------|----------|------|--------------|----------|--------------|
| POST | `/auth/register` | No | `{username, email, password, user_type?}` | `{message, user_id, user_type, token}` | 201, 400, 409, 500 |
| POST | `/auth/login` | No | `{username?, email?, password}` | `{message, user_id, user_type, has_students, access_token}` | 200, 400, 401, 500 |

### Chat Session Endpoints

| Method | Endpoint | Auth | Request Body | Response | Status Codes |
|--------|----------|------|--------------|----------|--------------|
| POST | `/chat/sessions` | Yes | `{title?}` | `{message, session_id, title}` | 201, 400, 401, 500 |
| GET | `/chat/sessions` | Yes | - | `{sessions: [...]}` | 200, 401, 500 |
| GET | `/chat/sessions/<id>` | Yes | - | `{session_id, title, created_at}` | 200, 401, 403, 500 |
| DELETE | `/chat/sessions/<id>` | Yes | - | `{message}` | 200, 401, 404, 500 |
| GET | `/chat/sessions/<id>/messages` | Yes | - | `{messages: [...]}` | 200, 401, 403, 500 |

### AI Tutor Endpoints

| Method | Endpoint | Auth | Request Body | Response | Status Codes |
|--------|----------|------|--------------|----------|--------------|
| POST | `/tutor/ask` | **No** ⚠️ | `{question, image?, subject?, session_id?, wrong_answers_context?}` | `{question, answer, subject, status, tokens_used, session_id?}` | 200, 400, 500 |
| POST | `/tutor/hint` | Yes | `{session_id}` | `{answer, message_type, hint_count, hints_remaining, tokens_used, status}` | 200, 400, 401, 500 |
| POST | `/tutor/solution` | Yes | `{session_id, subject?}` | `{answer, message_type, tokens_used, status}` | 200, 400, 401, 500 |
| POST | `/tutor/practice` | Yes | `{session_id, subject?}` | `{question, message_type, hint_count, tokens_used, status}` | 200, 400, 401, 500 |

### Progress Endpoints

| Method | Endpoint | Auth | Request Body | Response | Status Codes |
|--------|----------|------|--------------|----------|--------------|
| POST | `/progress/record-attempt` | Yes | `{session_id, subject, question, answer, is_correct}` | `{message, status}` | 201, 400, 401, 500 |
| GET | `/progress/student` | Yes | - | `{math, reading, grammar, total_sessions, overall_percentage, recent_activity}` | 200, 401, 500 |
| GET | `/progress/session/<id>` | Yes | - | `{session_id, by_subject, total_questions, total_correct, overall_percentage}` | 200, 401, 403, 500 |
| GET | `/progress/parent/<student_id>` | Yes | - | `{student_id, math, reading, grammar, ...}` | 200, 401, 403, 500 |

### SAT Testing Endpoints

| Method | Endpoint | Auth | Request Body | Response | Status Codes |
|--------|----------|------|--------------|----------|--------------|
| GET | `/test/categories` | Yes | - | `{categories: [...]}` | 200, 401, 500 |
| GET | `/test/questions/<category>` | Yes | - | `{category, category_name, questions: [...]}` | 200, 401, 404, 500 |
| POST | `/test/submit` | Yes | `{question_id, category, selected_answer}` | `{is_correct, correct_answer, explanation, status}` | 200, 400, 401, 404, 500 |
| GET | `/test/wrong-answers` | Yes | Query: `category?` | `{wrong_answers: [...]}` | 200, 401, 500 |

### User Profile Endpoints

| Method | Endpoint | Auth | Request Body | Response | Status Codes |
|--------|----------|------|--------------|----------|--------------|
| GET | `/user/profile` | Yes | - | `{user_id, username, email, created_at, student_code, subject_progress, ...}` | 200, 401, 404, 500 |
| GET | `/user/student-code` | Yes | - | `{student_code}` | 200, 401, 500 |

### Parent Endpoints

| Method | Endpoint | Auth | Request Body | Response | Status Codes |
|--------|----------|------|--------------|----------|--------------|
| POST | `/parent/link-student` | Yes | `{student_code}` | `{message, student_id, student_username}` | 201, 400, 401, 404, 409, 500 |
| GET | `/parent/students` | Yes | - | `{students: [...]}` | 200, 401, 500 |
| DELETE | `/parent/unlink-student/<id>` | Yes | - | `{message}` | 200, 401, 404, 500 |
| GET | `/parent/student/<id>/progress` | Yes | - | `{student_id, username, subject_progress, ...}` | 200, 401, 403, 404, 500 |

---

## Database Schema

### Table: `users`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique user identifier |
| `username` | TEXT | UNIQUE, NOT NULL | - | User's display name |
| `email` | TEXT | UNIQUE, NOT NULL | - | User's email address |
| `password_hash` | TEXT | NOT NULL | - | SHA-256 hashed password ⚠️ |
| `user_type` | TEXT | - | `'student'` | `'student'` or `'parent'` |
| `created_at` | TIMESTAMP | - | CURRENT_TIMESTAMP | Account creation time |

### Table: `sessions`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique session identifier |
| `user_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Owner user ID |
| `title` | TEXT | NOT NULL | - | Session title |
| `created_at` | TIMESTAMP | - | CURRENT_TIMESTAMP | Session creation time |

### Table: `messages`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique message identifier |
| `session_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Parent session ID |
| `user_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Author user ID |
| `question` | TEXT | NOT NULL | - | User's question text |
| `answer` | TEXT | - | - | AI response text |
| `subject` | TEXT | - | `'general'` | Subject category |
| `is_welcome` | BOOLEAN | - | 0 | Whether this is a welcome message |
| `message_type` | TEXT | - | `'response'` | Type: `response`, `hint`, `solution`, `practice`, `welcome` |
| `hint_count` | INTEGER | - | 0 | Number of hints given |
| `parent_message_id` | INTEGER | FOREIGN KEY | - | Parent question for hints/solutions |
| `image_data` | TEXT | - | NULL | Base64 encoded image data |
| `created_at` | TIMESTAMP | - | CURRENT_TIMESTAMP | Message creation time |

### Table: `question_attempts`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique attempt identifier |
| `user_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Student user ID |
| `session_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Related session ID |
| `subject` | TEXT | NOT NULL | - | Subject: `math`, `reading`, `grammar` |
| `question` | TEXT | NOT NULL | - | Question text |
| `answer` | TEXT | - | - | Student's answer |
| `is_correct` | BOOLEAN | - | 0 | Whether answer was correct |
| `attempt_number` | INTEGER | - | 1 | Attempt number for this question |
| `created_at` | TIMESTAMP | - | CURRENT_TIMESTAMP | Attempt time |

**Indexes:** `idx_question_attempts_user`, `idx_question_attempts_subject`

### Table: `student_progress`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique record identifier |
| `user_id` | INTEGER | NOT NULL, UNIQUE, FOREIGN KEY | - | Student user ID |
| `math_total` | INTEGER | - | 0 | Total math questions |
| `math_correct` | INTEGER | - | 0 | Correct math answers |
| `reading_total` | INTEGER | - | 0 | Total reading questions |
| `reading_correct` | INTEGER | - | 0 | Correct reading answers |
| `grammar_total` | INTEGER | - | 0 | Total grammar questions |
| `grammar_correct` | INTEGER | - | 0 | Correct grammar answers |
| `total_sessions` | INTEGER | - | 0 | Total study sessions |
| `last_updated` | TIMESTAMP | - | CURRENT_TIMESTAMP | Last update time |

### Table: `student_codes`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique record identifier |
| `user_id` | INTEGER | NOT NULL, UNIQUE, FOREIGN KEY | - | Student user ID |
| `code` | TEXT | NOT NULL, UNIQUE | - | 12-character linking code |
| `created_at` | TIMESTAMP | - | CURRENT_TIMESTAMP | Code creation time |

### Table: `parent_student_links`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique link identifier |
| `parent_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Parent user ID |
| `student_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Student user ID |
| `created_at` | TIMESTAMP | - | CURRENT_TIMESTAMP | Link creation time |

**Constraints:** UNIQUE(parent_id, student_id)

### Table: `sat_test_attempts`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique attempt identifier |
| `user_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Student user ID |
| `question_id` | TEXT | NOT NULL | - | Question identifier from JSON |
| `category` | TEXT | NOT NULL | - | Test category |
| `question_text` | TEXT | NOT NULL | - | Full question text |
| `selected_answer` | TEXT | NOT NULL | - | Student's selected answer |
| `correct_answer` | TEXT | NOT NULL | - | Correct answer |
| `is_correct` | BOOLEAN | - | 0 | Whether answer was correct |
| `explanation` | TEXT | - | - | Answer explanation |
| `created_at` | TIMESTAMP | - | CURRENT_TIMESTAMP | Attempt time |

**Indexes:** `idx_sat_attempts_user`, `idx_sat_attempts_category`

### Table: `subject_progress`

| Column | Type | Constraints | Default | Description |
|--------|------|-------------|---------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | - | Unique record identifier |
| `user_id` | INTEGER | NOT NULL, FOREIGN KEY | - | Student user ID |
| `category` | TEXT | NOT NULL | - | SAT category name |
| `total_attempted` | INTEGER | - | 0 | Total questions attempted |
| `total_correct` | INTEGER | - | 0 | Total correct answers |
| `last_updated` | TIMESTAMP | - | CURRENT_TIMESTAMP | Last update time |

**Constraints:** UNIQUE(user_id, category)

---

## Frontend Components

### Core Application Components

| Component | File | Props | State | Description |
|-----------|------|-------|-------|-------------|
| `App` | AppWithAuth.js:626-631 | None | None | Root component, wraps with AuthProvider |
| `AppContent` | AppWithAuth.js:634-647 | None | Uses `useAuth()` | Routing: AuthScreen or ChatApp |
| `AuthScreen` | AppWithAuth.js:43-94 | None | `currentPage`, `transitionKey` | Login/Register container |
| `ChatApp` | AppWithAuth.js:99-622 | None | Multiple (see below) | Main authenticated application |

### ChatApp State Variables

| State Variable | Type | Default | Description |
|----------------|------|---------|-------------|
| `input` | string | `""` | Current text input |
| `messages` | Array | `[]` | Chat message history |
| `selectedMode` | string | `"default"` | Subject mode selection |
| `currentSessionId` | number/null | `null` | Active session ID |
| `showHistory` | boolean | `true` | History sidebar visibility |
| `isLoading` | boolean | `false` | API request in progress |
| `isDarkMode` | boolean | `false` | Dark mode toggle |
| `selectedImage` | string/null | `null` | Base64 image data |
| `showProgressDashboard` | boolean | `false` | Progress view visibility |
| `showTestingScreen` | boolean | `false` | Testing view visibility |
| `showUserProfile` | boolean | `false` | Profile view visibility |
| `showParentDashboard` | boolean | `false` | Parent dashboard visibility |
| `showLinkStudentPrompt` | boolean | `false` | Link student modal visibility |
| `showUserMenu` | boolean | `false` | User dropdown visibility |
| `showModeMenu` | boolean | `false` | Mode picker visibility |

### Authentication Components

| Component | File | Props | Description |
|-----------|------|-------|-------------|
| `LoginForm` | LoginForm.js:5-189 | `onSwitchToRegister`, `onShowProgress` | Login form with parent modal |
| `RegisterForm` | RegisterForm.js | `onSwitchToLogin` | Registration form with user type |
| `AuthProvider` | AuthContext.js:13-138 | `children` | Auth context provider |

### Feature Components

| Component | File | Props | Description |
|-----------|------|-------|-------------|
| `ChatHistory` | ChatHistory.js:4-188 | `currentSessionId`, `onSessionSelect`, `onNewSession` | Session list sidebar |
| `TestingScreen` | TestingScreen.js:5-260 | `onBack` | SAT practice test interface |
| `UserProfile` | UserProfile.js:5-233 | `onBack` | Student profile with progress |
| `ParentDashboard` | ParentDashboard.js:80-335 | `onBack` | Parent monitoring dashboard |
| `LinkStudentPrompt` | LinkStudentPrompt.js | `onComplete`, `onSkip` | First-time parent linking |
| `ChildProgressDashboard` | ChildProgressDashboard.js | `onBack` | Progress visualization |
| `ViewProgress` | ViewProgress.js | `viewProgress`, `onTestingView` | Progress navigation |

### Utility Components

| Component | File | Props | Description |
|-----------|------|-------|-------------|
| `MarkdownRenderer` | AppWithAuth.js:18-40 | `content` | Renders markdown with ReactMarkdown |
| `SubjectGauge` | ParentDashboard.js:50-77 | `subject`, `percentage`, `index`, `visible` | Animated progress gauge |
| `TinyCircles` | TinyCircles.js | Various | UI decoration component |

---

## Frontend Context & Hooks

### AuthContext

| Export | Type | Description |
|--------|------|-------------|
| `useAuth()` | Hook | Access auth context |
| `AuthProvider` | Component | Context provider |

### useAuth() Return Values

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `user` | object/null | Current user data: `{username, user_id, user_type, has_students, token}` |
| `token` | string/null | JWT token |
| `loading` | boolean | Auth check in progress |
| `isAuthenticated` | boolean | Whether user is logged in |
| `login(username, password)` | async function | Login, returns `{success, error?, user_type?, has_students?}` |
| `register(username, email, password, userType)` | async function | Register, returns `{success, error?}` |
| `logout()` | function | Clear auth state and localStorage |
| `getAuthHeaders()` | function | Returns headers with Authorization and X-User-ID |

### Custom Hooks in Components

| Hook | Component | Purpose |
|------|-----------|---------|
| `useAnimatedValue(to, duration, start)` | ParentDashboard.js:16-38 | Animate numeric values |

---

## Configuration Variables

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | **Yes** ⚠️ | `'dev-secret-key...'` | JWT signing key |
| `OPENAI_API_KEY` | **Yes** | None | OpenAI API key |
| `DATABASE` | No | `'chat_app.db'` | SQLite database path |
| `DATABASE_URL` | No | `'sqlite:///chat_app.db'` | Full database URL |
| `FLASK_ENV` | No | `'development'` | Flask environment |
| `FLASK_DEBUG` | No | `1` | Debug mode flag |
| `LOG_LEVEL` | No | `'INFO'` | Logging level |
| `GOOGLE_CLOUD_PROJECT` | No | None | GCP project ID for secrets |

### Frontend Configuration (Hardcoded) ⚠️

| Variable | Value | Location | Issue |
|----------|-------|----------|-------|
| API_BASE_URL | `'http://127.0.0.1:5000'` | Multiple files | Hardcoded, not configurable |

---

## Constants & Enums

### User Types

| Value | Description | Access Level |
|-------|-------------|--------------|
| `'student'` | Student user (default) | Chat, tests, own progress |
| `'parent'` | Parent/guardian user | Parent dashboard, linked students |

### Message Types

| Value | Description | Usage |
|-------|-------------|-------|
| `'response'` | Standard AI response | Default type |
| `'welcome'` | Session welcome message | Auto-created on session |
| `'hint'` | Progressive hint | /tutor/hint endpoint |
| `'solution'` | Full solution | /tutor/solution endpoint |
| `'practice'` | Practice problem | /tutor/practice endpoint |
| `'question'` | User question | Frontend display |

### Subject/Mode Values

| Value | Label | Type |
|-------|-------|------|
| `'default'` / `'general'` | General | Both |
| `'math'` | Math | Both |
| `'reading_writing'` | Reading & Writing | Frontend |
| `'algebra'` | Algebra | Frontend |
| `'advanced_math'` | Advanced Math | Frontend |
| `'problem_solving'` | Problem Solving | Frontend |
| `'geometry'` | Geometry & Trig | Frontend |
| `'science'` | Science | Both |
| `'biology'` | Biology | Frontend |
| `'chemistry'` | Chemistry | Frontend |
| `'physics'` | Physics | Frontend |
| `'literature'` | Literature | Backend |
| `'reading'` | Reading | Backend progress |
| `'grammar'` | Grammar | Backend progress |

### SAT Categories (from sat_questions.json)

| Key | Display Name | Subject Area |
|-----|--------------|--------------|
| `algebra` | Algebra | math |
| `advanced_math` | Advanced Math | math |
| `problem_solving` | Problem Solving & Data Analysis | math |
| `geometry` | Geometry & Trigonometry | math |
| `reading_writing` | Reading & Writing | english |
| `craft_structure` | Craft and Structure | english |

---

## Identified Duplications

### Code Duplications to Resolve

| Issue | Locations | Recommended Action |
|-------|-----------|-------------------|
| Progress calculation logic | `get_student_progress()`, `get_student_progress_for_parent()`, `get_user_profile()`, `get_linked_student_progress()` | Extract to `calculate_progress(user_id)` helper |
| Database connection pattern | All endpoints using `with sqlite3.connect(DATABASE)` | Create `get_db()` context manager |
| Error response format | Multiple endpoints | Create `error_response(message, code)` helper |
| API fetch pattern | All frontend components | Create `api.js` service module |
| Auth header generation | All frontend components | Already in `getAuthHeaders()`, ensure usage |
| Subject display names | `UserProfile.js`, `ParentDashboard.js` | Create shared `constants/subjects.js` |
| Percentage calculation | Multiple locations | Create `calculatePercentage(correct, total)` utility |

### Variable Naming Inconsistencies

| Issue | Examples | Recommendation |
|-------|----------|----------------|
| Session ID naming | `session_id` (backend), `currentSessionId` (frontend) | Standardize to `sessionId` |
| User ID in headers | `X-User-ID` header vs `user_id` payload | Use only JWT payload |
| Token naming | `token`, `access_token`, `auth_token` | Standardize to `accessToken` |
| Progress table confusion | `student_progress` vs `subject_progress` | Document purpose clearly |

### Redundant Tables

| Table | Issue | Recommendation |
|-------|-------|----------------|
| `student_progress` | Stores math/reading/grammar totals | Duplicates `subject_progress` functionality |
| `question_attempts` | Overlaps with `sat_test_attempts` | Consider consolidation |

---

## Naming Conventions

### Backend Python

| Type | Convention | Example |
|------|------------|---------|
| Functions | snake_case | `get_student_progress()` |
| Variables | snake_case | `user_id`, `session_id` |
| Constants | SCREAMING_SNAKE_CASE | `DATABASE` |
| Classes | PascalCase | `Config`, `DevelopmentConfig` |
| Route decorators | lowercase with underscores | `/auth/login`, `/chat/sessions` |

### Frontend JavaScript

| Type | Convention | Example |
|------|------------|---------|
| Components | PascalCase | `ChatHistory`, `UserProfile` |
| Functions | camelCase | `handleSubmit`, `loadSessions` |
| State variables | camelCase | `isLoading`, `currentSessionId` |
| Constants | camelCase or SCREAMING_SNAKE | `modeOptions`, `ALL_SUBJECTS` |
| CSS classes | kebab-case | `chat-history`, `user-profile` |
| Files | PascalCase for components | `LoginForm.js`, `AuthContext.js` |

### Database

| Type | Convention | Example |
|------|------------|---------|
| Tables | snake_case, plural | `users`, `sessions`, `messages` |
| Columns | snake_case | `user_id`, `created_at`, `is_correct` |
| Indexes | idx_tablename_column | `idx_question_attempts_user` |
| Foreign keys | singular_id | `user_id`, `session_id` |

### API

| Type | Convention | Example |
|------|------------|---------|
| Endpoints | lowercase, hyphens | `/chat/sessions`, `/tutor/ask` |
| Query params | snake_case | `?category=math` |
| Request body | snake_case | `{session_id, user_type}` |
| Response body | snake_case | `{access_token, user_id}` |

---

## Appendix A: Quick Reference - All Functions

### Backend Functions Alphabetical

```
create_session()           generate_fallback_ai_response()  generate_student_code()
generate_token()           get_current_question_context()   get_hint()
get_linked_student_progress()  get_linked_students()       get_pedagogical_prompt()
get_session()              get_session_messages()           get_session_progress()
get_sessions()             get_solution()                   get_student_code()
get_student_progress()     get_student_progress_for_parent()  get_test_categories()
get_test_questions()       get_user_profile()               get_wrong_answers()
hash_password()            init_db()                        link_student_by_code()
load_sat_questions()       login()                          record_question_attempt()
register()                 require_auth()                   submit_test_answer()
tutor_ask()                unlink_student()                 verify_token()
```

### Frontend Functions Alphabetical

```
copyStudentCode()          createNewSession()               deleteSession()
detectPracticeIntent()     fetchStudents()                  fetchWrongAnswersContext()
formatDate()               getCategoryDisplayName()         getPerformanceMessage()
handleImageSelect()        handleLinkStudent()              handleSend/handleSubmit()
handleSessionSelect()      handleUnlinkStudent()            loadCategories()
loadProfile()              loadSessionMessages()            loadSessions()
loadWrongAnswers()         login()                          logout()
nextQuestion()             register()                       resetTest()
selectCategory()           submitAnswer()                   useAnimatedValue()
useAuth()
```

---

*This Data Dictionary should be updated whenever new functions, variables, or database tables are added to the codebase.*
