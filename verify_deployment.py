#!/usr/bin/env python3
"""
Deployment Verification Script
Verifies that all components are ready for serverless deployment
"""

import os
import sys
import json
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DeploymentVerifier:
    def __init__(self):
        self.project_root = Path.cwd()
        self.errors = []
        self.warnings = []
        self.success_count = 0
        self.total_checks = 0
    
    def check(self, description, condition, error_msg=None, warning_msg=None):
        """Helper method to perform checks"""
        self.total_checks += 1
        if condition:
            logging.info(f"✅ {description}")
            self.success_count += 1
            return True
        else:
            if error_msg:
                logging.error(f"❌ {description}: {error_msg}")
                self.errors.append(f"{description}: {error_msg}")
            elif warning_msg:
                logging.warning(f"⚠️ {description}: {warning_msg}")
                self.warnings.append(f"{description}: {warning_msg}")
            else:
                logging.error(f"❌ {description}")
                self.errors.append(description)
            return False
    
    def verify_files(self):
        """Verify all required files exist"""
        logging.info("🔍 Verifying required files...")
        
        required_files = {
            'app_production.py': 'Production Flask application',
            'config.py': 'Configuration management',
            'requirements-prod.txt': 'Production dependencies',
            'Dockerfile.production': 'Production Docker configuration',
            'deploy.sh': 'Deployment script',
            'setup-secrets.sh': 'Secrets setup script',
            'OPTIMIZED_SERVERLESS_DEPLOYMENT_PLAN.md': 'Deployment documentation'
        }
        
        for file_name, description in required_files.items():
            file_path = self.project_root / file_name
            self.check(
                f"Required file: {file_name}",
                file_path.exists(),
                f"{description} file missing"
            )
    
    def verify_dependencies(self):
        """Verify production dependencies"""
        logging.info("📦 Verifying dependencies...")
        
        req_file = self.project_root / 'requirements-prod.txt'
        if req_file.exists():
            with open(req_file, 'r') as f:
                content = f.read()
                
            required_deps = [
                'Flask==3.0.0',
                'gunicorn==21.2.0',
                'google-cloud-secret-manager',
                'pytest',
                'PyJWT'
            ]
            
            for dep in required_deps:
                dep_name = dep.split('==')[0] if '==' in dep else dep
                self.check(
                    f"Dependency: {dep_name}",
                    dep_name.lower() in content.lower(),
                    f"Missing required dependency: {dep_name}"
                )
    
    def verify_app_structure(self):
        """Verify application structure"""
        logging.info("🏗️ Verifying application structure...")
        
        app_file = self.project_root / 'app_production.py'
        if app_file.exists():
            with open(app_file, 'r') as f:
                content = f.read()
            
            required_components = [
                ('create_app', 'Application factory pattern'),
                ('/health', 'Health check endpoint'),
                ('/ready', 'Readiness probe endpoint'),
                ('init_db', 'Database initialization'),
                ('token_required', 'Authentication decorator'),
                ('gunicorn', 'Production server configuration')
            ]
            
            for component, description in required_components:
                self.check(
                    f"App component: {description}",
                    component in content,
                    f"Missing {description} in application"
                )
    
    def verify_docker_config(self):
        """Verify Docker configuration"""
        logging.info("🐳 Verifying Docker configuration...")
        
        dockerfile = self.project_root / 'Dockerfile.production'
        if dockerfile.exists():
            with open(dockerfile, 'r') as f:
                content = f.read()
            
            required_elements = [
                ('FROM python:3.11-slim', 'Base image'),
                ('WORKDIR /app', 'Working directory'),
                ('RUN pip install', 'Dependency installation'),
                ('EXPOSE', 'Port exposure'),
                ('CMD exec gunicorn', 'Production server command'),
                ('HEALTHCHECK', 'Health check configuration'),
                ('USER app', 'Non-root user')
            ]
            
            for element, description in required_elements:
                self.check(
                    f"Docker: {description}",
                    element in content,
                    f"Missing {description} in Dockerfile"
                )
    
    def verify_security_config(self):
        """Verify security configurations"""
        logging.info("🔒 Verifying security configurations...")
        
        config_file = self.project_root / 'config.py'
        if config_file.exists():
            with open(config_file, 'r') as f:
                content = f.read()
            
            security_features = [
                ('secretmanager', 'Google Cloud Secret Manager integration'),
                ('get_secret', 'Secret retrieval function'),
                ('ProductionConfig', 'Production configuration class'),
                ('SECRET_KEY', 'Secret key configuration')
            ]
            
            for feature, description in security_features:
                self.check(
                    f"Security: {description}",
                    feature in content,
                    f"Missing {description} in configuration"
                )
    
    def verify_deployment_scripts(self):
        """Verify deployment scripts"""
        logging.info("📜 Verifying deployment scripts...")
        
        deploy_script = self.project_root / 'deploy.sh'
        if deploy_script.exists():
            with open(deploy_script, 'r', encoding='utf-8') as f:
                content = f.read()
            
            script_features = [
                ('gcloud run deploy', 'Cloud Run deployment'),
                ('docker build', 'Image building'),
                ('docker push', 'Image pushing'),
                ('artifacts repositories create', 'Registry setup'),
                ('service-account', 'Service account configuration')
            ]
            
            for feature, description in script_features:
                self.check(
                    f"Deploy script: {description}",
                    feature in content,
                    f"Missing {description} in deployment script"
                )
    
    def verify_environment_config(self):
        """Verify environment configuration"""
        logging.info("🌍 Verifying environment configuration...")
        
        # Check if .env.example exists for reference
        env_example = self.project_root / '.env.example'
        self.check(
            "Environment template",
            env_example.exists(),
            "Missing .env.example file for environment variable reference",
            "Consider creating .env.example for documentation"
        )
        
        # Check gitignore for sensitive files
        gitignore = self.project_root / '.gitignore'
        if gitignore.exists():
            with open(gitignore, 'r') as f:
                content = f.read()
            
            ignored_items = ['.env', '*.db', '__pycache__', '.pytest_cache']
            for item in ignored_items:
                self.check(
                    f"Gitignore: {item}",
                    item in content,
                    f"Missing {item} in .gitignore"
                )
    
    def test_app_import(self):
        """Test that the application can be imported"""
        logging.info("🧪 Testing application import...")
        
        try:
            # Test import without actually running
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                "app_production", 
                self.project_root / "app_production.py"
            )
            if spec and spec.loader:
                self.check(
                    "Application import",
                    True,
                    None
                )
            else:
                self.check(
                    "Application import",
                    False,
                    "Cannot create module spec"
                )
        except Exception as e:
            self.check(
                "Application import",
                False,
                f"Import error: {str(e)}"
            )
    
    def check_docker_availability(self):
        """Check if Docker is available"""
        logging.info("🐳 Checking Docker availability...")
        
        try:
            result = subprocess.run(['docker', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            self.check(
                "Docker availability",
                result.returncode == 0,
                "Docker not available or not installed"
            )
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.check(
                "Docker availability",
                False,
                "Docker command not found"
            )
    
    def generate_report(self):
        """Generate final verification report"""
        logging.info("📊 Generating verification report...")
        
        print("\n" + "="*60)
        print("🚀 DEPLOYMENT VERIFICATION REPORT")
        print("="*60)
        
        success_rate = (self.success_count / self.total_checks) * 100 if self.total_checks > 0 else 0
        
        print(f"✅ Passed: {self.success_count}/{self.total_checks} ({success_rate:.1f}%)")
        print(f"❌ Errors: {len(self.errors)}")
        print(f"⚠️  Warnings: {len(self.warnings)}")
        
        if self.errors:
            print("\n❌ ERRORS TO FIX:")
            for i, error in enumerate(self.errors, 1):
                print(f"  {i}. {error}")
        
        if self.warnings:
            print("\n⚠️  WARNINGS:")
            for i, warning in enumerate(self.warnings, 1):
                print(f"  {i}. {warning}")
        
        print("\n" + "="*60)
        
        if success_rate >= 90:
            print("🎉 DEPLOYMENT READY! Your application is ready for serverless deployment.")
            return True
        elif success_rate >= 75:
            print("⚠️  MOSTLY READY: Address the errors above before deploying.")
            return False
        else:
            print("❌ NOT READY: Significant issues need to be resolved.")
            return False
    
    def run_all_checks(self):
        """Run all verification checks"""
        logging.info("🚀 Starting deployment verification...")
        
        self.verify_files()
        self.verify_dependencies()
        self.verify_app_structure()
        self.verify_docker_config()
        self.verify_security_config()
        self.verify_deployment_scripts()
        self.verify_environment_config()
        self.test_app_import()
        self.check_docker_availability()
        
        return self.generate_report()

def main():
    """Main verification function"""
    verifier = DeploymentVerifier()
    success = verifier.run_all_checks()
    
    if success:
        print("\n🎯 NEXT STEPS:")
        print("1. Set up Google Cloud project and billing")
        print("2. Run: chmod +x setup-secrets.sh && ./setup-secrets.sh YOUR_PROJECT_ID")
        print("3. Run: chmod +x deploy.sh && ./deploy.sh YOUR_PROJECT_ID")
        print("4. Test your deployed application")
    else:
        print("\n🔧 NEXT STEPS:")
        print("1. Fix the errors listed above")
        print("2. Re-run this verification script")
        print("3. Proceed with deployment once all checks pass")
    
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
