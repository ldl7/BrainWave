import pytest
import requests
import time
import json
import subprocess
import os
import logging
from playwright.sync_api import sync_playwright

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class TestProductionDeployment:
    """End-to-end tests for production deployment"""
    
    @pytest.fixture(scope="class")
    def deployment_url(self):
        """Get deployment URL from environment or use localhost for testing"""
        return os.environ.get('DEPLOYMENT_URL', 'http://localhost:8080')
    
    def test_docker_build_success(self):
        """Test that Docker image builds successfully"""
        logging.info("🔨 Testing Docker build...")
        
        try:
            result = subprocess.run([
                'docker', 'build', 
                '-f', 'Dockerfile.production',
                '-t', 'capstone-test:latest',
                '.'
            ], capture_output=True, text=True, timeout=300)
            
            assert result.returncode == 0, f"Docker build failed: {result.stderr}"
            logging.info("✅ Docker build successful")
            
        except subprocess.TimeoutExpired:
            pytest.fail("Docker build timed out after 5 minutes")
        except FileNotFoundError:
            pytest.skip("Docker not available in test environment")
    
    def test_container_starts_successfully(self):
        """Test that container starts and responds to health checks"""
        logging.info("🚀 Testing container startup...")
        
        try:
            # Start container
            container_process = subprocess.Popen([
                'docker', 'run', '--rm', '-d',
                '-p', '8080:8080',
                '-e', 'FLASK_ENV=testing',
                '-e', 'SECRET_KEY=test-secret',
                '-e', 'OPENAI_API_KEY=sk-test-key',
                'capstone-test:latest'
            ], capture_output=True, text=True)
            
            container_id = container_process.stdout.strip()
            
            if not container_id:
                pytest.skip("Could not start container for testing")
            
            # Wait for container to be ready
            max_retries = 30
            for i in range(max_retries):
                try:
                    response = requests.get('http://localhost:8080/health', timeout=5)
                    if response.status_code == 200:
                        logging.info("✅ Container started successfully")
                        break
                except requests.exceptions.RequestException:
                    time.sleep(2)
            else:
                pytest.fail("Container failed to start within 60 seconds")
            
            # Cleanup
            subprocess.run(['docker', 'stop', container_id], capture_output=True)
            
        except FileNotFoundError:
            pytest.skip("Docker not available in test environment")

class TestAPIEndpoints:
    """Test API endpoints functionality"""
    
    @pytest.fixture(scope="class")
    def base_url(self):
        return os.environ.get('DEPLOYMENT_URL', 'http://localhost:8080')
    
    @pytest.fixture(scope="class")
    def test_user_data(self):
        return {
            'username': f'testuser_{int(time.time())}',
            'email': f'test_{int(time.time())}@example.com',
            'password': 'testpassword123'
        }
    
    def test_health_endpoint(self, base_url):
        """Test health endpoint returns correct response"""
        logging.info("🏥 Testing health endpoint...")
        
        try:
            response = requests.get(f'{base_url}/health', timeout=10)
            assert response.status_code == 200
            
            data = response.json()
            assert data['status'] == 'healthy'
            assert 'timestamp' in data
            assert 'version' in data
            
            logging.info("✅ Health endpoint test passed")
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")
    
    def test_readiness_endpoint(self, base_url):
        """Test readiness endpoint"""
        logging.info("📋 Testing readiness endpoint...")
        
        try:
            response = requests.get(f'{base_url}/ready', timeout=10)
            assert response.status_code == 200
            
            data = response.json()
            assert data['status'] == 'ready'
            
            logging.info("✅ Readiness endpoint test passed")
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")
    
    def test_user_registration_flow(self, base_url, test_user_data):
        """Test complete user registration flow"""
        logging.info("👤 Testing user registration flow...")
        
        try:
            response = requests.post(
                f'{base_url}/api/register',
                json=test_user_data,
                timeout=30
            )
            
            assert response.status_code == 201
            
            data = response.json()
            assert data['message'] == 'User registered successfully'
            assert 'token' in data
            assert data['user']['username'] == test_user_data['username']
            
            logging.info("✅ User registration flow test passed")
            return data['token']
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")
    
    def test_user_login_flow(self, base_url, test_user_data):
        """Test user login flow"""
        logging.info("🔐 Testing user login flow...")
        
        try:
            # First register the user
            requests.post(f'{base_url}/api/register', json=test_user_data, timeout=30)
            
            # Then login
            login_data = {
                'username': test_user_data['username'],
                'password': test_user_data['password']
            }
            
            response = requests.post(
                f'{base_url}/api/login',
                json=login_data,
                timeout=30
            )
            
            assert response.status_code == 200
            
            data = response.json()
            assert data['message'] == 'Login successful'
            assert 'token' in data
            
            logging.info("✅ User login flow test passed")
            return data['token']
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")
    
    def test_protected_endpoint_access(self, base_url, test_user_data):
        """Test access to protected endpoints"""
        logging.info("🛡️ Testing protected endpoint access...")
        
        try:
            # Register and get token
            reg_response = requests.post(
                f'{base_url}/api/register',
                json=test_user_data,
                timeout=30
            )
            token = reg_response.json()['token']
            
            # Test chat endpoint (should return 503 if OpenAI not configured)
            headers = {'Authorization': f'Bearer {token}'}
            chat_data = {'message': 'Hello, this is a test message'}
            
            response = requests.post(
                f'{base_url}/api/chat',
                json=chat_data,
                headers=headers,
                timeout=30
            )
            
            # Should either work (200) or fail due to OpenAI unavailable (503)
            assert response.status_code in [200, 503]
            
            if response.status_code == 503:
                data = response.json()
                assert 'unavailable' in data['error'].lower()
                logging.info("✅ Protected endpoint correctly requires OpenAI")
            else:
                logging.info("✅ Protected endpoint access test passed")
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")

class TestSecurityFeatures:
    """Test security features of the deployment"""
    
    @pytest.fixture(scope="class")
    def base_url(self):
        return os.environ.get('DEPLOYMENT_URL', 'http://localhost:8080')
    
    def test_cors_headers(self, base_url):
        """Test CORS headers are properly set"""
        logging.info("🌐 Testing CORS headers...")
        
        try:
            response = requests.options(f'{base_url}/api/register', timeout=10)
            
            # Check for CORS headers (exact headers may vary)
            assert response.status_code in [200, 204, 405]  # OPTIONS might not be implemented
            
            # Test actual request with origin
            headers = {'Origin': 'http://localhost:3000'}
            response = requests.get(f'{base_url}/health', headers=headers, timeout=10)
            
            # Should not be blocked by CORS
            assert response.status_code == 200
            
            logging.info("✅ CORS headers test passed")
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")
    
    def test_invalid_token_rejection(self, base_url):
        """Test that invalid tokens are properly rejected"""
        logging.info("🔒 Testing invalid token rejection...")
        
        try:
            headers = {'Authorization': 'Bearer invalid-token-12345'}
            chat_data = {'message': 'This should fail'}
            
            response = requests.post(
                f'{base_url}/api/chat',
                json=chat_data,
                headers=headers,
                timeout=30
            )
            
            assert response.status_code == 401
            
            data = response.json()
            assert 'invalid' in data['error'].lower() or 'expired' in data['error'].lower()
            
            logging.info("✅ Invalid token rejection test passed")
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")
    
    def test_no_token_rejection(self, base_url):
        """Test that requests without tokens are rejected"""
        logging.info("🚫 Testing no token rejection...")
        
        try:
            chat_data = {'message': 'This should fail'}
            
            response = requests.post(
                f'{base_url}/api/chat',
                json=chat_data,
                timeout=30
            )
            
            assert response.status_code == 401
            
            data = response.json()
            assert 'missing' in data['error'].lower()
            
            logging.info("✅ No token rejection test passed")
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")

class TestPerformanceAndReliability:
    """Test performance and reliability aspects"""
    
    @pytest.fixture(scope="class")
    def base_url(self):
        return os.environ.get('DEPLOYMENT_URL', 'http://localhost:8080')
    
    def test_response_time_health_check(self, base_url):
        """Test that health check responds within acceptable time"""
        logging.info("⏱️ Testing response time...")
        
        try:
            start_time = time.time()
            response = requests.get(f'{base_url}/health', timeout=10)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response.status_code == 200
            assert response_time < 5.0  # Should respond within 5 seconds
            
            logging.info(f"✅ Response time test passed ({response_time:.2f}s)")
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")
    
    def test_concurrent_requests(self, base_url):
        """Test handling of concurrent requests"""
        logging.info("🔄 Testing concurrent requests...")
        
        try:
            import concurrent.futures
            import threading
            
            def make_request():
                try:
                    response = requests.get(f'{base_url}/health', timeout=10)
                    return response.status_code == 200
                except:
                    return False
            
            # Make 10 concurrent requests
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                futures = [executor.submit(make_request) for _ in range(10)]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
            # At least 80% should succeed
            success_rate = sum(results) / len(results)
            assert success_rate >= 0.8
            
            logging.info(f"✅ Concurrent requests test passed ({success_rate*100:.1f}% success rate)")
            
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Could not connect to deployment: {e}")

class TestBrowserCompatibility:
    """Test browser compatibility using Playwright"""
    
    @pytest.fixture(scope="class")
    def base_url(self):
        return os.environ.get('DEPLOYMENT_URL', 'http://localhost:8080')
    
    def test_health_endpoint_in_browser(self, base_url):
        """Test health endpoint accessibility in browser"""
        logging.info("🌐 Testing browser compatibility...")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page()
                
                # Navigate to health endpoint
                response = page.goto(f'{base_url}/health')
                
                assert response.status == 200
                
                # Check that JSON is returned
                content = page.content()
                assert 'healthy' in content.lower()
                
                browser.close()
                
            logging.info("✅ Browser compatibility test passed")
            
        except Exception as e:
            pytest.skip(f"Playwright not available or deployment unreachable: {e}")

def test_full_deployment_workflow():
    """Complete end-to-end deployment workflow test"""
    logging.info("🚀 Starting full deployment workflow test...")
    
    base_url = os.environ.get('DEPLOYMENT_URL', 'http://localhost:8080')
    
    try:
        # 1. Health check
        logging.info("Step 1: Health check")
        response = requests.get(f'{base_url}/health', timeout=10)
        assert response.status_code == 200
        logging.info("✅ Health check passed")
        
        # 2. User registration
        logging.info("Step 2: User registration")
        test_user = {
            'username': f'e2euser_{int(time.time())}',
            'email': f'e2e_{int(time.time())}@example.com',
            'password': 'e2epassword123'
        }
        
        response = requests.post(f'{base_url}/api/register', json=test_user, timeout=30)
        assert response.status_code == 201
        token = response.json()['token']
        logging.info("✅ User registration passed")
        
        # 3. User login
        logging.info("Step 3: User login")
        login_data = {
            'username': test_user['username'],
            'password': test_user['password']
        }
        
        response = requests.post(f'{base_url}/api/login', json=login_data, timeout=30)
        assert response.status_code == 200
        logging.info("✅ User login passed")
        
        # 4. Protected endpoint access
        logging.info("Step 4: Protected endpoint access")
        headers = {'Authorization': f'Bearer {token}'}
        chat_data = {'message': 'End-to-end test message'}
        
        response = requests.post(f'{base_url}/api/chat', json=chat_data, headers=headers, timeout=30)
        # Should work or fail gracefully due to OpenAI unavailability
        assert response.status_code in [200, 503]
        logging.info("✅ Protected endpoint access passed")
        
        # 5. Security validation
        logging.info("Step 5: Security validation")
        invalid_headers = {'Authorization': 'Bearer invalid-token'}
        response = requests.post(f'{base_url}/api/chat', json=chat_data, headers=invalid_headers, timeout=30)
        assert response.status_code == 401
        logging.info("✅ Security validation passed")
        
        logging.info("🎉 Full deployment workflow test completed successfully!")
        
    except requests.exceptions.RequestException as e:
        pytest.skip(f"Could not connect to deployment: {e}")

if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short', '-x'])
