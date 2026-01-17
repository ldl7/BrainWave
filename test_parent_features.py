# test_parent_features.py
import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:5000"

# Global variables to store state
student_headers = None
parent_headers = None

def print_step(step):
    print(f"\n{'='*50}")
    print(f"STEP: {step}")
    print(f"{'='*50}")

def test_endpoint(method, endpoint, headers=None, json_data=None):
    print(f"\n{'='*30} REQUEST {'='*30}")
    print(f"{method} {endpoint}")
    print("\nHeaders:", json.dumps(headers, indent=2) if headers else "None")
    print("\nRequest Body:", json.dumps(json_data, indent=2) if json_data else "None")
    
    url = f"{BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=json_data)
        
        print(f"\n{'='*30} RESPONSE ({response.status_code}) {'='*30}")
        print("Headers:", json.dumps(dict(response.headers), indent=2))
        
        try:
            response_data = response.json()
            print("\nResponse Body:", json.dumps(response_data, indent=2))
        except:
            print("\nResponse Body (raw):", response.text)
        
        return response
    except Exception as e:
        print(f"\n{'='*30} ERROR {'='*30}")
        print(f"Error: {str(e)}")
        if 'response' in locals():
            print(f"Status Code: {response.status_code}")
            print("Response Text:", response.text)
        return None

def ensure_user(username, email, password):
    """Ensure a user exists, register if they don't."""
    # First try to log in
    login_data = {"username": username, "password": password}
    login_response = test_endpoint("POST", "/auth/login", json_data=login_data)
    
    if login_response and login_response.status_code == 200:
        print(f"User {username} logged in successfully")
        token = login_response.json().get('access_token')
        print(f"Retrieved token: {token[:20]}...")  # Print first 20 chars for debugging
        return {"Authorization": f"Bearer {token}"}
    
    # If login fails, try to register
    print(f"User {username} not found, registering...")
    user_data = {
        "username": username,
        "email": email,
        "password": password
    }
    register_response = test_endpoint("POST", "/auth/register", json_data=user_data)
    
    if register_response and register_response.status_code == 201:
        print(f"User {username} registered successfully")
        token = register_response.json().get('access_token')
        print(f"Retrieved token: {token[:20]}...")  # Print first 20 chars for debugging
        return {"Authorization": f"Bearer {token}"}
    
    print(f"Failed to register user {username}")
    if login_response:
        print(f"Login response: {login_response.text}")
    if register_response:
        print(f"Register response: {register_response.text}")
    return None

def create_test_session(headers, title="Test Session"):
    """Helper function to create a test session with detailed logging."""
    print("\n" + "="*50)
    print("CREATING TEST SESSION")
    print("="*50)
    
    session_data = {"title": title}
    print(f"\nSession Data: {json.dumps(session_data, indent=2)}")
    print(f"Using Headers: {json.dumps(headers, indent=2)}")
    
    response = test_endpoint("POST", "/chat/sessions", headers=headers, json_data=session_data)
    
    if response is None:
        print("\nERROR: No response received from server")
        return None
        
    print(f"\nSession Creation Status: {response.status_code}")
    
    if response.status_code in (200, 201):  # 201 is the correct status code for successful creation
        session_data = response.json()
        session_id = session_data.get('session_id') or session_data.get('id')
        print(f"\nSuccessfully created session with ID: {session_id}")
        print(f"Response: {json.dumps(session_data, indent=2)}")
        return session_id
    else:
        print("\nFailed to create session. Response:")
        try:
            print(json.dumps(response.json(), indent=2))
        except:
            print(response.text)
        return None

def add_test_message(headers, session_id, question, subject="math"):
    """Helper function to add a test message."""
    message_data = {
        "session_id": session_id,
        "question": question,
        "subject": subject
    }
    return test_endpoint("POST", "/tutor/ask", headers=headers, json_data=message_data)

def main():
    global student_headers, parent_headers
    
    # 1. Ensure Parent exists and get auth token
    print_step("1. Ensuring Parent Account")
    parent_headers = ensure_user("test_parent", "parent@test.com", "parent123")
    if not parent_headers:
        print("Failed to set up parent account")
        return

    # 2. Ensure Student exists and get auth token
    print_step("2. Ensuring Student Account")
    student_headers = ensure_user("test_student", "student@test.com", "student123")
    if not student_headers:
        print("Failed to set up student account")
        return

    # 3. Create a test session as student
    print_step("3. Creating Test Session")
    session_id = create_test_session(student_headers, "Math Study Session")
    if not session_id:
        print("Failed to create test session")
        return

    # 4. Add test messages
    print_step("4. Adding Test Messages")
    messages = [
        "How do I solve 2x + 5 = 15?",
        "What's the Pythagorean theorem?"
    ]
    for msg in messages:
        add_test_message(student_headers, session_id, msg)
        time.sleep(1)  # Add delay between messages

    # 5. Test getting the session and messages as student
    print("\n" + "="*50)
    print("STEP: 5. Testing Session and Message Retrieval")
    print("="*50 + "\n")
    
    # Get all sessions
    sessions = test_endpoint("GET", "/chat/sessions", headers=student_headers)
    if sessions and sessions.status_code == 200:
        sessions_data = sessions.json()
        if 'sessions' in sessions_data and sessions_data['sessions']:
            # Get the first session
            session = sessions_data['sessions'][0]
            session_id = session.get('session_id') or session.get('id')
            print(f"Retrieved session ID: {session_id}")
        else:
            print("No sessions found")
            return
        test_endpoint("GET", f"/chat/sessions/{session_id}", headers=student_headers)
        test_endpoint("GET", f"/chat/sessions/{session_id}/messages", headers=student_headers)
    
    print("\nTest completed!")

if __name__ == "__main__":
    main()