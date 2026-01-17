#!/usr/bin/env python3
"""
Test script for progress tracking system.
Tests recording attempts and retrieving progress data.
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_endpoint(method, endpoint, headers=None, json_data=None):
    """Helper function to test endpoints with detailed logging."""
    print(f"\n{'='*50}")
    print(f"{method} {endpoint}")
    print(f"{'='*50}")
    
    if headers:
        print(f"Headers: {json.dumps(headers, indent=2)}")
    if json_data:
        print(f"Request Body: {json.dumps(json_data, indent=2)}")
    
    url = f"{BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=json_data)
        
        print(f"\nStatus: {response.status_code}")
        try:
            response_data = response.json()
            print(f"Response: {json.dumps(response_data, indent=2)}")
        except:
            print(f"Response: {response.text}")
        
        return response
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

def main():
    print("\n" + "="*60)
    print("PROGRESS TRACKING SYSTEM TEST")
    print("="*60)
    
    # Step 1: Register/Login student
    print("\n[STEP 1] Registering student...")
    student_data = {
        "username": "progress_student",
        "email": "progress@student.com",
        "password": "student123"
    }
    
    login_response = test_endpoint("POST", "/auth/login", json_data=student_data)
    if login_response and login_response.status_code == 200:
        student_token = login_response.json().get('access_token')
        student_id = login_response.json().get('user_id')
        print(f"✓ Student logged in (ID: {student_id})")
    else:
        # Register if login fails
        print("Student not found, registering...")
        register_response = test_endpoint("POST", "/auth/register", json_data=student_data)
        if register_response and register_response.status_code == 201:
            # Registration returns 'token', login returns 'access_token'
            student_token = register_response.json().get('access_token') or register_response.json().get('token')
            student_id = register_response.json().get('user_id')
            print(f"✓ Student registered (ID: {student_id})")
        else:
            print("Failed to register student")
            return
    
    student_headers = {"Authorization": f"Bearer {student_token}"}
    
    # Step 2: Create a session
    print("\n[STEP 2] Creating study session...")
    session_data = {"title": "Progress Tracking Test Session"}
    session_response = test_endpoint("POST", "/chat/sessions", headers=student_headers, json_data=session_data)
    
    if session_response and session_response.status_code == 201:
        session_id = session_response.json().get('session_id')
        print(f"✓ Session created (ID: {session_id})")
    else:
        print("Failed to create session")
        return
    
    # Step 3: Record question attempts
    print("\n[STEP 3] Recording question attempts...")
    
    attempts = [
        {"subject": "math", "question": "What is 2+2?", "answer": "4", "is_correct": True},
        {"subject": "math", "question": "What is 5*3?", "answer": "15", "is_correct": True},
        {"subject": "math", "question": "What is 10/2?", "answer": "5", "is_correct": True},
        {"subject": "reading", "question": "What is the main theme?", "answer": "Good answer", "is_correct": True},
        {"subject": "reading", "question": "Who is the protagonist?", "answer": "Wrong answer", "is_correct": False},
        {"subject": "grammar", "question": "Is this correct?", "answer": "Yes", "is_correct": True},
        {"subject": "grammar", "question": "Fix the sentence", "answer": "Incorrect fix", "is_correct": False},
    ]
    
    for i, attempt in enumerate(attempts, 1):
        attempt_data = {
            "session_id": session_id,
            "subject": attempt["subject"],
            "question": attempt["question"],
            "answer": attempt["answer"],
            "is_correct": attempt["is_correct"]
        }
        
        response = test_endpoint("POST", "/progress/record-attempt", headers=student_headers, json_data=attempt_data)
        
        if response and response.status_code == 201:
            status = "✓" if attempt["is_correct"] else "✗"
            print(f"{status} Recorded: {attempt['subject'].upper()} - {attempt['question'][:30]}...")
        else:
            print(f"✗ Failed to record attempt")
        
        time.sleep(0.5)  # Small delay between requests
    
    # Step 4: Get student progress
    print("\n[STEP 4] Retrieving student progress...")
    progress_response = test_endpoint("GET", "/progress/student", headers=student_headers)
    
    if progress_response and progress_response.status_code == 200:
        progress = progress_response.json()
        print("\n" + "="*50)
        print("STUDENT PROGRESS SUMMARY")
        print("="*50)
        print(f"Math:     {progress['math']['correct']}/{progress['math']['total']} ({progress['math']['percentage']}%)")
        print(f"Reading:  {progress['reading']['correct']}/{progress['reading']['total']} ({progress['reading']['percentage']}%)")
        print(f"Grammar:  {progress['grammar']['correct']}/{progress['grammar']['total']} ({progress['grammar']['percentage']}%)")
        print(f"\nOverall:  {progress['overall_percentage']}%")
        print(f"Total Questions Answered: {progress['total_questions_answered']}")
        print("="*50)
    
    # Step 5: Get session progress
    print("\n[STEP 5] Retrieving session progress...")
    session_progress_response = test_endpoint("GET", f"/progress/session/{session_id}", headers=student_headers)
    
    if session_progress_response and session_progress_response.status_code == 200:
        session_progress = session_progress_response.json()
        print("\n" + "="*50)
        print("SESSION PROGRESS SUMMARY")
        print("="*50)
        for subject, stats in session_progress['by_subject'].items():
            print(f"{subject.upper()}: {stats['correct']}/{stats['total']} ({stats['percentage']}%)")
        print(f"\nSession Overall: {session_progress['overall_percentage']}%")
        print("="*50)
    
    # Step 6: Test parent progress viewing (if parent exists)
    print("\n[STEP 6] Testing parent progress viewing...")
    parent_data = {
        "username": "progress_parent",
        "email": "progress@parent.com",
        "password": "parent123"
    }
    
    parent_login = test_endpoint("POST", "/auth/login", json_data=parent_data)
    if parent_login and parent_login.status_code == 200:
        parent_token = parent_login.json().get('access_token')
        parent_id = parent_login.json().get('user_id')
        print(f"✓ Parent logged in (ID: {parent_id})")
        
        parent_headers = {"Authorization": f"Bearer {parent_token}"}
        
        # Try to view student progress (will fail without link, but tests the endpoint)
        parent_progress = test_endpoint("GET", f"/progress/parent/{student_id}", headers=parent_headers)
        if parent_progress and parent_progress.status_code == 403:
            print("✓ Parent access control working (not linked to student)")
        elif parent_progress and parent_progress.status_code == 200:
            print("✓ Parent can view student progress")
    else:
        print("Parent registration/login failed - skipping parent test")
    
    print("\n" + "="*60)
    print("PROGRESS TRACKING TEST COMPLETED")
    print("="*60)

if __name__ == "__main__":
    main()
