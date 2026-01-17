# Progress Tracking System Documentation

## Overview

The progress tracking system elegantly monitors student performance across three core subjects: **Math**, **Reading**, and **Grammar**. It provides comprehensive analytics at multiple levels (overall, per-subject, per-session) and enables parents to monitor their linked students' progress.

## Architecture

### Database Schema

#### 1. `question_attempts` Table
Tracks individual question attempts by students.

```sql
CREATE TABLE question_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_id INTEGER NOT NULL,
    subject TEXT NOT NULL,           -- 'math', 'reading', 'grammar'
    question TEXT NOT NULL,
    answer TEXT,
    is_correct BOOLEAN DEFAULT 0,
    attempt_number INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (session_id) REFERENCES sessions (id)
)
```

#### 2. `student_progress` Table
Aggregated progress statistics per student.

```sql
CREATE TABLE student_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    math_total INTEGER DEFAULT 0,
    math_correct INTEGER DEFAULT 0,
    reading_total INTEGER DEFAULT 0,
    reading_correct INTEGER DEFAULT 0,
    grammar_total INTEGER DEFAULT 0,
    grammar_correct INTEGER DEFAULT 0,
    total_sessions INTEGER DEFAULT 0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
```

### Key Features

- **Automatic Aggregation**: When a question attempt is recorded, the `student_progress` table is automatically updated
- **Subject-Specific Tracking**: Separate counters for each subject
- **Percentage Calculations**: Real-time percentage calculations for each subject
- **Session-Level Analytics**: Track performance within individual study sessions
- **Parent Access Control**: Parents can only view progress for linked students

## API Endpoints

### 1. Record Question Attempt
**POST** `/progress/record-attempt`

Records a student's question attempt and updates their progress.

**Request:**
```json
{
    "session_id": 9,
    "subject": "math",
    "question": "What is 2+2?",
    "answer": "4",
    "is_correct": true
}
```

**Response (201):**
```json
{
    "message": "Attempt recorded successfully",
    "status": "success"
}
```

**Parameters:**
- `session_id` (required): ID of the study session
- `subject` (required): One of `math`, `reading`, `grammar`
- `question` (optional): The question text
- `answer` (optional): The student's answer
- `is_correct` (required): Boolean indicating if the answer was correct

---

### 2. Get Student Progress
**GET** `/progress/student`

Retrieves comprehensive progress data for the authenticated student.

**Response (200):**
```json
{
    "math": {
        "total": 3,
        "correct": 3,
        "percentage": 100.0
    },
    "reading": {
        "total": 2,
        "correct": 1,
        "percentage": 50.0
    },
    "grammar": {
        "total": 2,
        "correct": 1,
        "percentage": 50.0
    },
    "total_sessions": 1,
    "overall_percentage": 71.4,
    "total_questions_answered": 7,
    "recent_activity": [
        {
            "subject": "math",
            "attempted": 3,
            "correct": 3
        },
        {
            "subject": "reading",
            "attempted": 2,
            "correct": 1
        },
        {
            "subject": "grammar",
            "attempted": 2,
            "correct": 1
        }
    ]
}
```

**Data Returned:**
- Per-subject statistics (total, correct, percentage)
- Overall progress percentage
- Total questions answered across all subjects
- Recent activity breakdown by subject

---

### 3. Get Session Progress
**GET** `/progress/session/<session_id>`

Retrieves progress data for a specific study session.

**Response (200):**
```json
{
    "session_id": 9,
    "by_subject": {
        "math": {
            "total": 3,
            "correct": 3,
            "percentage": 100.0
        },
        "reading": {
            "total": 2,
            "correct": 1,
            "percentage": 50.0
        },
        "grammar": {
            "total": 2,
            "correct": 1,
            "percentage": 50.0
        }
    },
    "total_questions": 7,
    "total_correct": 5,
    "overall_percentage": 71.4
}
```

**Data Returned:**
- Per-subject statistics within the session
- Total questions answered in the session
- Overall session performance percentage

---

### 4. Get Student Progress for Parent
**GET** `/progress/parent/<student_id>`

Allows a parent to view their linked student's progress.

**Response (200):**
```json
{
    "student_id": 6,
    "math": {
        "total": 3,
        "correct": 3,
        "percentage": 100.0
    },
    "reading": {
        "total": 2,
        "correct": 1,
        "percentage": 50.0
    },
    "grammar": {
        "total": 2,
        "correct": 1,
        "percentage": 50.0
    },
    "total_sessions": 1,
    "overall_percentage": 71.4,
    "total_questions_answered": 7
}
```

**Access Control:**
- Returns `403 Forbidden` if parent is not linked to the student
- Requires valid JWT token in Authorization header

---

## Frontend Integration

### Progress Bar Component Example

```javascript
// Fetch student progress
const response = await fetch('/progress/student', {
    headers: { 'Authorization': `Bearer ${token}` }
});
const progress = await response.json();

// Display progress bars
<ProgressBar 
    subject="Math" 
    correct={progress.math.correct}
    total={progress.math.total}
    percentage={progress.math.percentage}
/>

<ProgressBar 
    subject="Reading" 
    correct={progress.reading.correct}
    total={progress.reading.total}
    percentage={progress.reading.percentage}
/>

<ProgressBar 
    subject="Grammar" 
    correct={progress.grammar.correct}
    total={progress.grammar.total}
    percentage={progress.grammar.percentage}
/>

// Overall progress
<OverallProgress percentage={progress.overall_percentage} />
```

### Recording Attempts

When a student answers a question, record it:

```javascript
await fetch('/progress/record-attempt', {
    method: 'POST',
    headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        session_id: currentSessionId,
        subject: 'math',
        question: 'What is 2+2?',
        answer: studentAnswer,
        is_correct: isAnswerCorrect
    })
});
```

## Testing

Run the comprehensive test suite:

```bash
docker-compose exec backend python test_progress_tracking.py
```

This test:
1. Creates a student account
2. Creates a study session
3. Records 7 question attempts across all three subjects
4. Retrieves and displays student progress
5. Retrieves and displays session progress
6. Tests parent access control

## Design Principles

### 1. **Elegance**
- Minimal database queries
- Automatic aggregation on write (not read)
- Clean, intuitive API responses

### 2. **Scalability**
- Indexed queries on `user_id` and `subject`
- Efficient aggregation using SQL GROUP BY
- Separate progress table prevents repeated calculations

### 3. **Accuracy**
- Real-time updates to progress statistics
- Atomic transactions ensure data consistency
- Percentage calculations handle edge cases (0 total questions)

### 4. **Security**
- JWT authentication required for all endpoints
- Parent access control via `parent_student_links` table
- Session ownership verification

### 5. **Extensibility**
- Easy to add new subjects (just add new columns to `student_progress`)
- Support for additional metrics (time spent, hints used, etc.)
- Foundation for advanced analytics and recommendations

## Future Enhancements

1. **Time-Based Analytics**
   - Track progress over time periods (daily, weekly, monthly)
   - Identify improvement trends

2. **Difficulty Levels**
   - Track performance by question difficulty
   - Adaptive difficulty based on performance

3. **Comparative Analytics**
   - Compare student performance against class averages
   - Identify strengths and areas for improvement

4. **Recommendations**
   - Suggest focus areas based on weak subjects
   - Recommend practice problems for improvement

5. **Gamification**
   - Badges for milestones (100% in a subject, streak days, etc.)
   - Leaderboards (optional, privacy-aware)
   - Achievement tracking

## Performance Considerations

- **Query Performance**: Indexed on `user_id` and `subject` for fast lookups
- **Write Performance**: Aggregation happens at write time, not read time
- **Storage**: Minimal overhead with denormalized progress table
- **Scalability**: Can handle thousands of students with minimal performance impact

## Error Handling

All endpoints return appropriate HTTP status codes:
- `200 OK`: Successful GET request
- `201 Created`: Successful POST request (attempt recorded)
- `400 Bad Request`: Missing required parameters
- `401 Unauthorized`: Missing or invalid authentication token
- `403 Forbidden`: Access denied (e.g., parent not linked to student)
- `500 Internal Server Error`: Server-side error

## Example Usage Flow

```
1. Student logs in → receives JWT token
2. Student creates a study session
3. Student answers questions in the session
4. For each question:
   - POST /progress/record-attempt (records attempt)
   - student_progress table is automatically updated
5. Student views their progress:
   - GET /progress/student (overall progress)
   - GET /progress/session/{id} (session-specific progress)
6. Parent (if linked) views student progress:
   - GET /progress/parent/{student_id}
```

---

**Version**: 1.0  
**Last Updated**: December 2, 2025  
**Status**: Production Ready
