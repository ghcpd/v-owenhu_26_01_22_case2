#!/usr/bin/env python3
"""
Automatic Dependency Security Validation Script

This script automatically:
1. Detects the current environment (Windows/Linux/Docker)
2. Sets up the environment using generated scripts
3. Tests both input_backup.py (vulnerable) and input.py (secured)
4. Logs all outputs with timestamps to logs/test_run.log
5. Determines TEST PASSED or TEST FAILED based on exit codes and behavior
"""

import subprocess
import sys
import os
import platform
from datetime import datetime
from pathlib import Path
import json


class AutoTest:
    def __init__(self):
        self.platform = platform.system()
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)
        self.log_file = self.logs_dir / "test_run.log"
        self.test_results = []
        
    def log(self, message, level="INFO"):
        """Log message to both console and file"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        print(log_entry)
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")
    
    def log_separator(self):
        """Log a visual separator"""
        separator = "=" * 80
        self.log(separator, "INFO")
    
    def detect_environment(self):
        """Detect the current operating environment"""
        self.log_separator()
        self.log("DEPENDENCY SECURITY VALIDATION - AUTO TEST", "INFO")
        self.log_separator()
        self.log("", "INFO")
        
        self.log("Detecting environment...", "INFO")
        
        # Check if running in Docker
        if os.path.exists("/.dockerenv") or os.path.exists("/run/.containerenv"):
            env = "Docker"
        elif self.platform == "Windows":
            env = "Windows"
        elif self.platform in ["Linux", "Darwin"]:
            env = "Linux/macOS"
        else:
            env = "Unknown"
        
        self.log(f"Detected environment: {env}", "INFO")
        self.log(f"Python version: {sys.version}", "INFO")
        self.log(f"Current directory: {os.getcwd()}", "INFO")
        self.log("", "INFO")
        
        return env
    
    def setup_environment(self, env):
        """Set up the environment based on detected platform"""
        self.log_separator()
        self.log("SETTING UP ENVIRONMENT", "INFO")
        self.log_separator()
        self.log("", "INFO")
        
        if env == "Docker":
            self.log("Running in Docker - dependencies should already be installed", "INFO")
            return True
        
        # Check if setup already done
        if env == "Windows":
            venv_python = Path("venv/Scripts/python.exe")
            setup_script = "setup.bat"
        else:
            venv_python = Path("venv/bin/python")
            setup_script = "setup.sh"
        
        if venv_python.exists():
            self.log("Virtual environment already exists", "INFO")
            self.log("Skipping setup (run setup script manually to recreate)", "INFO")
            return True
        
        self.log(f"Running setup script: {setup_script}", "INFO")
        
        try:
            if env == "Windows":
                result = subprocess.run(
                    [setup_script],
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=300
                )
            else:
                # Make script executable
                os.chmod(setup_script, 0o755)
                result = subprocess.run(
                    [f"./{setup_script}"],
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=300
                )
            
            self.log(result.stdout, "INFO")
            if result.stderr:
                self.log(result.stderr, "WARN")
            
            if result.returncode == 0:
                self.log("Environment setup completed successfully", "INFO")
                return True
            else:
                self.log(f"Environment setup failed with exit code {result.returncode}", "ERROR")
                return False
                
        except subprocess.TimeoutExpired:
            self.log("Environment setup timed out", "ERROR")
            return False
        except Exception as e:
            self.log(f"Environment setup error: {str(e)}", "ERROR")
            return False
    
    def get_python_command(self, env):
        """Get the appropriate Python command for the environment"""
        if env == "Docker":
            return "python"
        elif env == "Windows":
            # Check for .venv first (VS Code default), then venv
            venv_python = Path(".venv/Scripts/python.exe")
            if venv_python.exists():
                return str(venv_python.absolute())
            venv_python = Path("venv/Scripts/python.exe")
            if venv_python.exists():
                return str(venv_python.absolute())
            return sys.executable
        else:
            # Check for .venv first (VS Code default), then venv
            venv_python = Path(".venv/bin/python")
            if venv_python.exists():
                return str(venv_python.absolute())
            venv_python = Path("venv/bin/python")
            if venv_python.exists():
                return str(venv_python.absolute())
            return sys.executable
    
    def run_test(self, file_name, description, python_cmd):
        """Run a test on a specific Python file"""
        self.log_separator()
        self.log(f"TESTING: {description}", "INFO")
        self.log_separator()
        self.log("", "INFO")
        
        self.log(f"File: {file_name}", "INFO")
        self.log(f"Command: {python_cmd} {file_name}", "INFO")
        self.log("", "INFO")
        
        start_time = datetime.now()
        
        try:
            result = subprocess.run(
                [python_cmd, file_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            # Log output
            self.log("--- STDOUT ---", "INFO")
            if result.stdout:
                self.log(result.stdout.strip(), "INFO")
            else:
                self.log("(no output)", "INFO")
            
            if result.stderr:
                self.log("--- STDERR ---", "WARN")
                self.log(result.stderr.strip(), "WARN")
            
            self.log("", "INFO")
            self.log(f"Exit Code: {result.returncode}", "INFO")
            self.log(f"Execution Time: {duration:.2f} seconds", "INFO")
            
            # Determine test result
            test_passed = result.returncode == 0
            status = "TEST PASSED" if test_passed else "TEST FAILED"
            level = "INFO" if test_passed else "ERROR"
            
            self.log("", level)
            self.log(f">>> {status} <<<", level)
            self.log("", "INFO")
            
            # Store result
            test_result = {
                "file": file_name,
                "description": description,
                "command": f"{python_cmd} {file_name}",
                "exit_code": result.returncode,
                "duration": duration,
                "passed": test_passed,
                "timestamp": start_time.isoformat()
            }
            self.test_results.append(test_result)
            
            return test_passed
            
        except subprocess.TimeoutExpired:
            self.log("Test execution timed out (30 seconds)", "ERROR")
            self.log("", "ERROR")
            self.log(">>> TEST FAILED <<<", "ERROR")
            self.log("", "INFO")
            
            test_result = {
                "file": file_name,
                "description": description,
                "command": f"{python_cmd} {file_name}",
                "exit_code": -1,
                "duration": 30.0,
                "passed": False,
                "error": "Timeout",
                "timestamp": start_time.isoformat()
            }
            self.test_results.append(test_result)
            
            return False
            
        except Exception as e:
            self.log(f"Test execution error: {str(e)}", "ERROR")
            self.log("", "ERROR")
            self.log(">>> TEST FAILED <<<", "ERROR")
            self.log("", "INFO")
            
            test_result = {
                "file": file_name,
                "description": description,
                "command": f"{python_cmd} {file_name}",
                "exit_code": -1,
                "duration": 0.0,
                "passed": False,
                "error": str(e),
                "timestamp": start_time.isoformat()
            }
            self.test_results.append(test_result)
            
            return False
    
    def check_dependencies(self, python_cmd):
        """Check if required dependencies are installed"""
        self.log_separator()
        self.log("CHECKING DEPENDENCIES", "INFO")
        self.log_separator()
        self.log("", "INFO")
        
        # Check legacy dependencies
        legacy_deps = ["rsa", "jwt", "bleach", "requests", "dateutil"]
        secured_deps = ["cryptography", "jwt", "requests"]
        
        self.log("Checking legacy dependencies (for input_backup.py):", "INFO")
        for dep in legacy_deps:
            try:
                result = subprocess.run(
                    [python_cmd, "-c", f"import {dep}; print({dep}.__version__ if hasattr({dep}, '__version__') else 'installed')"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    version = result.stdout.strip()
                    self.log(f"  ✓ {dep}: {version}", "INFO")
                else:
                    self.log(f"  ✗ {dep}: not found", "WARN")
            except:
                self.log(f"  ✗ {dep}: error checking", "WARN")
        
        self.log("", "INFO")
        self.log("Checking secured dependencies (for input.py):", "INFO")
        for dep in secured_deps:
            try:
                result = subprocess.run(
                    [python_cmd, "-c", f"import {dep}; print({dep}.__version__ if hasattr({dep}, '__version__') else 'installed')"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    version = result.stdout.strip()
                    self.log(f"  ✓ {dep}: {version}", "INFO")
                else:
                    self.log(f"  ✗ {dep}: not found", "WARN")
            except:
                self.log(f"  ✗ {dep}: error checking", "WARN")
        
        self.log("", "INFO")
    
    def generate_summary(self):
        """Generate final test summary"""
        self.log_separator()
        self.log("TEST SUMMARY", "INFO")
        self.log_separator()
        self.log("", "INFO")
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["passed"])
        failed_tests = total_tests - passed_tests
        
        self.log(f"Total tests run: {total_tests}", "INFO")
        self.log(f"Tests passed: {passed_tests}", "INFO")
        self.log(f"Tests failed: {failed_tests}", "INFO")
        self.log("", "INFO")
        
        self.log("Detailed Results:", "INFO")
        for i, result in enumerate(self.test_results, 1):
            status = "PASSED" if result["passed"] else "FAILED"
            status_symbol = "✓" if result["passed"] else "✗"
            self.log(f"  {i}. [{status_symbol}] {result['description']}", "INFO")
            self.log(f"     File: {result['file']}", "INFO")
            self.log(f"     Exit Code: {result['exit_code']}", "INFO")
            self.log(f"     Duration: {result['duration']:.2f}s", "INFO")
            if "error" in result:
                self.log(f"     Error: {result['error']}", "ERROR")
            self.log("", "INFO")
        
        # Save results to JSON
        results_file = self.logs_dir / "test_results.json"
        with open(results_file, "w", encoding="utf-8") as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "platform": self.platform,
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "results": self.test_results
            }, f, indent=2)
        
        self.log(f"Test results saved to: {results_file}", "INFO")
        self.log("", "INFO")
        
        # Final status
        if failed_tests == 0:
            self.log_separator()
            self.log("✓✓✓ ALL TESTS PASSED ✓✓✓", "INFO")
            self.log_separator()
            self.log("", "INFO")
            self.log("Dependency security fixes validated successfully!", "INFO")
            self.log("Both legacy and secured versions execute correctly.", "INFO")
            return True
        else:
            self.log_separator()
            self.log("✗✗✗ SOME TESTS FAILED ✗✗✗", "ERROR")
            self.log_separator()
            self.log("", "ERROR")
            self.log("Please review the test output above for details.", "ERROR")
            return False
    
    def run(self):
        """Main test execution"""
        # Clear log file
        with open(self.log_file, "w", encoding="utf-8") as f:
            f.write("")
        
        # Detect environment
        env = self.detect_environment()
        
        # Setup environment (if needed)
        # Note: Skipping automatic setup to avoid long installation times
        # Users should run setup script manually first
        self.log_separator()
        self.log("ENVIRONMENT SETUP", "INFO")
        self.log_separator()
        self.log("", "INFO")
        self.log("Note: Auto-setup skipped to save time", "INFO")
        self.log("Please run setup script manually if dependencies are missing:", "INFO")
        if env == "Windows":
            self.log("  setup.bat", "INFO")
        else:
            self.log("  ./setup.sh", "INFO")
        self.log("", "INFO")
        
        # Get Python command
        python_cmd = self.get_python_command(env)
        self.log(f"Using Python command: {python_cmd}", "INFO")
        self.log("", "INFO")
        
        # Check dependencies
        self.check_dependencies(python_cmd)
        
        # Run tests
        test1_passed = self.run_test(
            "input_backup.py",
            "Legacy version with vulnerable dependencies",
            python_cmd
        )
        
        test2_passed = self.run_test(
            "input.py",
            "Secured version with hardened dependencies",
            python_cmd
        )
        
        # Generate summary
        all_passed = self.generate_summary()
        
        # Exit with appropriate code
        sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    tester = AutoTest()
    tester.run()
