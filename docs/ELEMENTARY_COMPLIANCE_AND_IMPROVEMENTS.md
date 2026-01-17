# BrainWave Elementary (K-6): Legal Compliance & Improvement Plan

**Created:** January 17, 2026  
**Target Audience:** Elementary Students (Grades 4-6, Ages 9-12)  
**Status:** Action Plan for District Deployment

---

## Table of Contents

1. [Legal Compliance Requirements](#part-i-legal-compliance-requirements)
2. [Internal Improvements](#part-ii-internal-improvements)
3. [Implementation Priority Matrix](#part-iii-implementation-priority-matrix)
4. [Detailed Action Items](#part-iv-detailed-action-items)

---

# PART I: LEGAL COMPLIANCE REQUIREMENTS

## 1. COPPA (Children's Online Privacy Protection Act) - CRITICAL

**Applies to:** Children under 13 years old  
**Penalty:** Up to $50,120 per violation

### Required Changes:

| # | Requirement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 1.1 | **Verifiable Parental Consent** | ❌ None | Add consent workflow before child account creation | 🔴 CRITICAL |
| 1.2 | **Privacy Policy for Children** | ❌ None | Create child-specific privacy policy | 🔴 CRITICAL |
| 1.3 | **Data Collection Disclosure** | ❌ None | Document all data collected from children | 🔴 CRITICAL |
| 1.4 | **Parental Access to Data** | ⚠️ Partial (progress only) | Allow parents to view/download all child data | 🟡 HIGH |
| 1.5 | **Parental Data Deletion Rights** | ❌ None | Add "Delete My Child's Data" feature | 🔴 CRITICAL |
| 1.6 | **Data Retention Limits** | ❌ Indefinite | Implement auto-deletion policy (e.g., 2 years post-graduation) | 🟡 HIGH |
| 1.7 | **No Behavioral Advertising** | ✅ Compliant | No ads in platform | ✅ Done |
| 1.8 | **Minimize Data Collection** | ⚠️ Partial | Audit and remove unnecessary data fields | 🟡 HIGH |
| 1.9 | **Third-Party Disclosure** | ⚠️ OpenAI API | Document OpenAI data handling, add DPA | 🔴 CRITICAL |

### Implementation Tasks:

```
[ ] 1.1.1 Create parent registration flow (parent creates account first)
[ ] 1.1.2 Add child account creation under parent supervision
[ ] 1.1.3 Implement email verification for parental consent
[ ] 1.1.4 Add "I am the parent/guardian" checkbox with legal language
[ ] 1.2.1 Draft COPPA-compliant privacy policy
[ ] 1.2.2 Add privacy policy acceptance during registration
[ ] 1.3.1 Create data collection inventory document
[ ] 1.5.1 Add DELETE /user/delete-child-data endpoint
[ ] 1.5.2 Add "Delete All Data" button in parent dashboard
[ ] 1.6.1 Add data_retention_until column to users table
[ ] 1.6.2 Create scheduled job to purge expired data
[ ] 1.9.1 Review OpenAI's Data Processing Agreement
[ ] 1.9.2 Add OpenAI disclosure to privacy policy
```

---

## 2. FERPA (Family Educational Rights and Privacy Act) - CRITICAL

**Applies to:** Schools receiving federal funding  
**Requirement:** Protects student educational records

### Required Changes:

| # | Requirement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 2.1 | **School as Data Controller** | ❌ Direct-to-consumer | Add school administrator role/controls | 🟡 HIGH |
| 2.2 | **Directory Information Policy** | ❌ None | Define what's shareable vs. protected | 🟡 HIGH |
| 2.3 | **Parent Access Rights** | ✅ Via linking | Already implemented | ✅ Done |
| 2.4 | **Audit Trail** | ❌ None | Log all data access events | 🔴 CRITICAL |
| 2.5 | **Data Security Standards** | ⚠️ Partial | Encrypt PII at rest, not just in transit | 🟡 HIGH |
| 2.6 | **Annual Notification** | ❌ None | Document notification process for schools | 🟢 MEDIUM |

### Implementation Tasks:

```
[ ] 2.1.1 Add 'school_admin' user_type
[ ] 2.1.2 Create school administrator dashboard
[ ] 2.1.3 Add school_id foreign key to users table
[ ] 2.4.1 Create audit_logs table
[ ] 2.4.2 Log: login, data access, data export, data deletion
[ ] 2.4.3 Add audit log viewer for administrators
[ ] 2.5.1 Encrypt sensitive columns (email, progress data)
[ ] 2.5.2 Implement field-level encryption for PII
```

---

## 3. CIPA (Children's Internet Protection Act) - MEDIUM

**Applies to:** Schools receiving E-Rate funding  
**Requirement:** Content filtering and internet safety

### Required Changes:

| # | Requirement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 3.1 | **Content Filtering** | ⚠️ AI moderation only | Add explicit content filter for AI responses | 🟡 HIGH |
| 3.2 | **Monitoring Capability** | ⚠️ Partial | Enable school admin to review chat logs | 🟡 HIGH |
| 3.3 | **Internet Safety Education** | ❌ None | Add safety tips/reminders in UI | 🟢 MEDIUM |

### Implementation Tasks:

```
[ ] 3.1.1 Add content moderation prompt to OpenAI system message
[ ] 3.1.2 Implement keyword blocklist for inappropriate content
[ ] 3.1.3 Add AI response filtering layer
[ ] 3.2.1 Add school admin access to student chat logs
[ ] 3.2.2 Add flagging system for concerning content
[ ] 3.3.1 Add "Stay Safe Online" tips in UI
```

---

## 4. New Jersey State Laws - MEDIUM

**Applies to:** Madison School District specifically

### Required Changes:

| # | Requirement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 4.1 | **NJ Student Data Privacy Act** | ❌ None | Ensure no data sale, targeted advertising | ✅ Compliant |
| 4.2 | **Data Breach Notification** | ❌ None | Implement 72-hour notification process | 🟡 HIGH |
| 4.3 | **Student Data Security** | ⚠️ Partial | Annual security assessment documentation | 🟢 MEDIUM |

### Implementation Tasks:

```
[ ] 4.2.1 Create data breach response plan document
[ ] 4.2.2 Add admin notification system for security events
[ ] 4.3.1 Document security measures for district review
```

---

## 5. Accessibility (ADA/Section 508) - MEDIUM

**Applies to:** Educational technology in public schools

### Required Changes:

| # | Requirement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 5.1 | **Screen Reader Support** | ❌ Limited | Add ARIA labels throughout UI | 🟡 HIGH |
| 5.2 | **Keyboard Navigation** | ⚠️ Partial | Ensure all features accessible via keyboard | 🟡 HIGH |
| 5.3 | **Color Contrast** | ⚠️ Unknown | Audit and fix contrast ratios (4.5:1 min) | 🟢 MEDIUM |
| 5.4 | **Text Scaling** | ⚠️ Unknown | Ensure UI works at 200% zoom | 🟢 MEDIUM |
| 5.5 | **Alt Text for Images** | ❌ None | Add alt text for all images | 🟢 MEDIUM |

### Implementation Tasks:

```
[ ] 5.1.1 Add aria-label to all interactive elements
[ ] 5.1.2 Add aria-live regions for dynamic content
[ ] 5.2.1 Add tabindex and focus management
[ ] 5.2.2 Implement keyboard shortcuts for common actions
[ ] 5.3.1 Run color contrast audit (use axe-core)
[ ] 5.3.2 Fix any contrast violations
[ ] 5.4.1 Test UI at 200% browser zoom
[ ] 5.5.1 Add alt text to logo, icons, uploaded images
```

---

# PART II: INTERNAL IMPROVEMENTS

## 1. Age-Appropriate UI/UX - HIGH PRIORITY

### Current Issues:
- UI designed for high school students (SAT prep)
- Text may be too small for younger readers
- No audio support for developing readers
- No gamification/engagement features

### Required Changes:

| # | Improvement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 1.1 | **Larger UI Elements** | Standard sizing | Increase button/text sizes 20-30% | 🔴 CRITICAL |
| 1.2 | **Simplified Navigation** | Multiple menus | Streamline to 3-4 main options | 🟡 HIGH |
| 1.3 | **Fun/Engaging Design** | Professional/minimal | Add friendly colors, animations, mascot | 🟡 HIGH |
| 1.4 | **Audio Support** | ❌ None | Add text-to-speech for questions/answers | 🟡 HIGH |
| 1.5 | **Progress Gamification** | Basic gauges | Add badges, streaks, achievements | 🟢 MEDIUM |
| 1.6 | **Age-Appropriate Language** | SAT-level | Simplify AI response vocabulary | 🔴 CRITICAL |

### Implementation Tasks:

```
[ ] 1.1.1 Increase base font size from 14px to 18px
[ ] 1.1.2 Increase button padding by 30%
[ ] 1.1.3 Add touch-friendly tap targets (min 44x44px)
[ ] 1.2.1 Redesign sidebar for simpler navigation
[ ] 1.2.2 Add icon-based navigation for young users
[ ] 1.3.1 Create friendly color palette (bright, inviting)
[ ] 1.3.2 Add subtle animations for engagement
[ ] 1.3.3 Consider adding mascot character
[ ] 1.4.1 Integrate Web Speech API for TTS
[ ] 1.4.2 Add "Read Aloud" button for AI responses
[ ] 1.5.1 Create achievements table in database
[ ] 1.5.2 Add badge display in user profile
[ ] 1.5.3 Implement streak tracking
[ ] 1.6.1 Update AI system prompt for elementary vocabulary
[ ] 1.6.2 Add grade-level parameter to AI requests
```

---

## 2. Content Adaptation - HIGH PRIORITY

### Current Issues:
- SAT question bank not appropriate for K-6
- Subject categories focused on SAT
- No elementary curriculum alignment

### Required Changes:

| # | Improvement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 2.1 | **Elementary Question Bank** | SAT questions | Create/source K-6 questions | 🔴 CRITICAL |
| 2.2 | **Subject Categories** | SAT-focused | Update to elementary subjects | 🔴 CRITICAL |
| 2.3 | **Curriculum Standards** | None | Add Common Core alignment | 🟡 HIGH |
| 2.4 | **Difficulty Levels** | SAT difficulty | Add grade-level difficulty settings | 🟡 HIGH |

### Implementation Tasks:

```
[ ] 2.1.1 Create elementary_questions.json structure
[ ] 2.1.2 Source/create questions for grades 4-6
[ ] 2.1.3 Categorize by subject and grade level
[ ] 2.2.1 Update category definitions for elementary
[ ] 2.2.2 Add: Math, Reading, Writing, Science, Social Studies
[ ] 2.3.1 Map questions to Common Core standards
[ ] 2.3.2 Add standard_id field to questions
[ ] 2.4.1 Add grade_level field to questions
[ ] 2.4.2 Add grade selector in testing UI
```

---

## 3. Parent Dashboard Enhancements - MEDIUM PRIORITY

### Current Issues:
- Focused on SAT metrics
- No homework help tracking
- Missing engagement metrics

### Required Changes:

| # | Improvement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 3.1 | **Elementary Metrics** | SAT scores | Track homework help, foundational skills | 🟡 HIGH |
| 3.2 | **Engagement Tracking** | Basic session count | Add time spent, questions asked, streaks | 🟡 HIGH |
| 3.3 | **Weekly Reports** | None | Email weekly progress summaries | 🟢 MEDIUM |
| 3.4 | **Goal Setting** | None | Allow parents to set learning goals | 🟢 MEDIUM |

### Implementation Tasks:

```
[ ] 3.1.1 Update progress tracking for elementary subjects
[ ] 3.1.2 Add foundational skill metrics (reading level, math fluency)
[ ] 3.2.1 Track session duration
[ ] 3.2.2 Add streak tracking to database
[ ] 3.2.3 Display engagement metrics in dashboard
[ ] 3.3.1 Create email template for weekly reports
[ ] 3.3.2 Add scheduled email job
[ ] 3.4.1 Add goals table to database
[ ] 3.4.2 Create goal setting UI in parent dashboard
```

---

## 4. Security Hardening - HIGH PRIORITY

### Current Issues (from Architecture.md):
- ✅ Bcrypt password hashing (already implemented)
- ✅ Rate limiting (already implemented)
- ⚠️ Token lifetime reduced but still stored in localStorage
- ❌ No audit logging
- ❌ No session revocation

### Required Changes:

| # | Improvement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 4.1 | **Audit Logging** | ❌ None | Log all data access and modifications | 🔴 CRITICAL |
| 4.2 | **Session Management** | localStorage | Consider httpOnly cookies | 🟡 HIGH |
| 4.3 | **Input Sanitization** | Basic validation | Add XSS prevention for all inputs | 🟡 HIGH |
| 4.4 | **SQL Injection Prevention** | Parameterized queries | Verify all queries use parameters | 🟡 HIGH |
| 4.5 | **Error Message Sanitization** | Exposes details | Remove stack traces from responses | 🟢 MEDIUM |

### Implementation Tasks:

```
[ ] 4.1.1 Create audit_logs table
[ ] 4.1.2 Add logging middleware for all protected endpoints
[ ] 4.1.3 Log: user_id, action, target, timestamp, ip_address
[ ] 4.2.1 Evaluate cookie-based auth vs localStorage
[ ] 4.2.2 If cookies, implement CSRF protection
[ ] 4.3.1 Add bleach/html sanitization for all text inputs
[ ] 4.3.2 Sanitize AI responses before display
[ ] 4.4.1 Audit all SQL queries for parameterization
[ ] 4.5.1 Create generic error handler
[ ] 4.5.2 Remove exception details from production responses
```

---

## 5. Performance & Scalability - MEDIUM PRIORITY

### Current Issues:
- SQLite not suitable for production scale
- In-memory conversation context lost on restart
- No caching layer

### Required Changes:

| # | Improvement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 5.1 | **Database Migration** | SQLite | Migrate to PostgreSQL | 🟡 HIGH |
| 5.2 | **Connection Pooling** | None | Add database connection pool | 🟡 HIGH |
| 5.3 | **Caching** | None | Add Redis for session/context caching | 🟢 MEDIUM |
| 5.4 | **Load Testing** | None | Verify system handles expected load | 🟢 MEDIUM |

### Implementation Tasks:

```
[ ] 5.1.1 Update requirements.txt with psycopg2
[ ] 5.1.2 Create PostgreSQL migration script
[ ] 5.1.3 Update DATABASE_URL configuration
[ ] 5.2.1 Add SQLAlchemy with connection pooling
[ ] 5.3.1 Add Redis for conversation context
[ ] 5.3.2 Implement session caching
[ ] 5.4.1 Create load test suite
[ ] 5.4.2 Test with expected concurrent users
```

---

## 6. Code Quality & Architecture - MEDIUM PRIORITY

### Current Issues:
- Monolithic app.py (2100+ lines)
- Duplicate progress tracking tables
- Hardcoded frontend API URLs

### Required Changes:

| # | Improvement | Current State | Action Needed | Priority |
|---|-------------|---------------|---------------|----------|
| 6.1 | **Modularize Backend** | Single file | Split into Flask Blueprints | 🟢 MEDIUM |
| 6.2 | **Unify Progress Tables** | Two tables | Consolidate to single source of truth | 🟢 MEDIUM |
| 6.3 | **API URL Configuration** | Hardcoded | Environment-based configuration | 🟡 HIGH |
| 6.4 | **Test Coverage** | None | Add unit and integration tests | 🟡 HIGH |

### Implementation Tasks:

```
[ ] 6.1.1 Create blueprints/ directory structure
[ ] 6.1.2 Extract auth routes to auth_bp
[ ] 6.1.3 Extract chat routes to chat_bp
[ ] 6.1.4 Extract tutor routes to tutor_bp
[ ] 6.1.5 Extract progress routes to progress_bp
[ ] 6.2.1 Create migration to unify progress tables
[ ] 6.2.2 Update all endpoints to use unified table
[ ] 6.3.1 Create frontend config module
[ ] 6.3.2 Replace all hardcoded URLs
[ ] 6.4.1 Set up pytest framework
[ ] 6.4.2 Add tests for critical paths (auth, progress)
```

---

# PART III: IMPLEMENTATION PRIORITY MATRIX

## Phase 1: Legal Blockers (Week 1-2) 🔴

These MUST be completed before district deployment:

| Item | Description | Est. Hours |
|------|-------------|------------|
| COPPA 1.1-1.4 | Parental consent workflow | 16 |
| COPPA 1.5 | Data deletion feature | 8 |
| COPPA 1.9 | OpenAI data handling documentation | 4 |
| FERPA 2.4 | Audit logging | 12 |
| Age-Appropriate 1.6 | AI response vocabulary adjustment | 4 |
| **Total** | | **44 hours** |

## Phase 2: Core Improvements (Week 2-3) 🟡

High priority for elementary audience:

| Item | Description | Est. Hours |
|------|-------------|------------|
| UI 1.1-1.2 | Larger elements, simplified navigation | 12 |
| UI 1.4 | Audio/TTS support | 8 |
| Content 2.1-2.2 | Elementary question bank structure | 16 |
| Security 4.1 | Complete audit logging | 8 |
| API Config 6.3 | Environment-based URLs | 4 |
| **Total** | | **48 hours** |

## Phase 3: Polish & Enhancement (Week 3-4) 🟢

Nice-to-have improvements:

| Item | Description | Est. Hours |
|------|-------------|------------|
| UI 1.3, 1.5 | Gamification, engaging design | 16 |
| Parent 3.2-3.4 | Enhanced dashboard metrics | 12 |
| Accessibility 5.1-5.5 | Full a11y compliance | 16 |
| Database 5.1-5.2 | PostgreSQL migration | 12 |
| **Total** | | **56 hours** |

---

# PART IV: DETAILED ACTION ITEMS

## Immediate Actions (Start Now)

### 1. Create Privacy Policy Page
```
Files to create:
- frontend/src/PrivacyPolicy.js
- frontend/src/PrivacyPolicy.css
- backend: GET /legal/privacy-policy endpoint
```

### 2. Add Parental Consent Flow
```
Database changes:
- ALTER TABLE users ADD COLUMN parent_consent_date TIMESTAMP
- ALTER TABLE users ADD COLUMN parent_consent_method TEXT
- ALTER TABLE users ADD COLUMN parent_email TEXT

New endpoints:
- POST /auth/register-parent (parent creates account)
- POST /auth/add-child (parent adds child under their account)
- POST /auth/verify-consent (email verification for consent)
```

### 3. Create Audit Log System
```
Database changes:
- CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    action TEXT NOT NULL,
    target_type TEXT,
    target_id INTEGER,
    ip_address TEXT,
    user_agent TEXT,
    details JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
  )

Add logging to:
- All authentication events
- All data access (progress, chat history)
- All data modifications
- Parent access to child data
```

### 4. Update AI System Prompt for Elementary
```python
# Current (SAT-focused):
"You are an expert SAT tutor..."

# New (Elementary-focused):
"You are a friendly and encouraging tutor helping elementary school 
students (grades 4-6, ages 9-12) with their learning. Use simple, 
age-appropriate language. Break down complex concepts into small, 
easy-to-understand steps. Be patient, supportive, and celebrate 
their efforts. Avoid using words or concepts beyond a 6th grade 
reading level unless explaining them carefully."
```

### 5. Add Data Deletion Endpoint
```python
@app.route('/user/delete-child-data/<int:child_id>', methods=['DELETE'])
@require_auth
def delete_child_data(child_id):
    """
    COPPA-required: Parent can delete all child data.
    Must be parent linked to this child.
    """
    # Verify parent-child relationship
    # Delete: messages, sessions, progress, attempts
    # Anonymize: audit logs (keep for compliance, remove PII)
    # Return confirmation
```

---

## Summary Statistics

| Category | Critical | High | Medium | Total Items |
|----------|----------|------|--------|-------------|
| COPPA Compliance | 5 | 3 | 1 | 9 |
| FERPA Compliance | 1 | 3 | 1 | 5 |
| CIPA Compliance | 0 | 2 | 1 | 3 |
| State Laws | 0 | 1 | 1 | 2 |
| Accessibility | 0 | 2 | 3 | 5 |
| UI/UX Improvements | 2 | 3 | 1 | 6 |
| Content Adaptation | 2 | 2 | 0 | 4 |
| Security | 1 | 3 | 1 | 5 |
| Performance | 0 | 2 | 2 | 4 |
| Code Quality | 0 | 2 | 2 | 4 |
| **TOTALS** | **11** | **23** | **13** | **47** |

**Estimated Total Implementation Time:** 148 hours (4-5 weeks at full capacity)

---

*Document maintained by: Development Team*  
*Next Review Date: Before district pilot deployment*
