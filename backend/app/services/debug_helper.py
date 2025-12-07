import os
from groq import Groq

def check_environment_status():
    """
    Helper function to check environment setup and API connectivity.
    Returns a dict with status information.
    """
    status = {
        "groq_api_key_set": False,
        "groq_api_key_length": 0,
        "groq_client_test": False,
        "error_message": None
    }
    
    try:
        # Check API key
        api_key = os.getenv("GROQ_API_KEY")
        if api_key:
            status["groq_api_key_set"] = True
            status["groq_api_key_length"] = len(api_key)
            print(f"[DEBUG] Groq API key found: {api_key[:10]}... (length: {len(api_key)})")
        else:
            print(f"[DEBUG] Groq API key not found in environment")
            status["error_message"] = "GROQ_API_KEY not set"
            return status
        
        # Test Groq client initialization
        try:
            client = Groq(api_key=api_key)
            status["groq_client_test"] = True
            print(f"[DEBUG] Groq client initialized successfully")
        except Exception as e:
            print(f"[DEBUG] Groq client initialization failed: {str(e)}")
            status["error_message"] = f"Groq client init failed: {str(e)}"
            
    except Exception as e:
        print(f"[DEBUG] Environment check failed: {str(e)}")
        status["error_message"] = f"Environment check failed: {str(e)}"
    
    return status

def log_audio_file_info(file_path: str):
    """
    Helper function to log detailed information about an audio file.
    """
    try:
        if not os.path.exists(file_path):
            print(f"[DEBUG] Audio file does not exist: {file_path}")
            return
        
        file_size = os.path.getsize(file_path)
        print(f"[DEBUG] Audio file info:")
        print(f"[DEBUG]   Path: {file_path}")
        print(f"[DEBUG]   Size: {file_size} bytes")
        print(f"[DEBUG]   Exists: {os.path.exists(file_path)}")
        print(f"[DEBUG]   Readable: {os.access(file_path, os.R_OK)}")
        
        # Try to read first few bytes to check if file is valid
        try:
            with open(file_path, 'rb') as f:
                first_bytes = f.read(10)
                print(f"[DEBUG]   First 10 bytes: {first_bytes}")
        except Exception as e:
            print(f"[DEBUG]   Error reading file: {str(e)}")
            
    except Exception as e:
        print(f"[DEBUG] Error getting audio file info: {str(e)}")

def test_whisper_api(test_file_path: str = None):
    """
    Helper function to test Whisper API with a small test file.
    """
    try:
        print(f"[DEBUG] Testing Whisper API...")
        
        # Check environment first
        env_status = check_environment_status()
        if not env_status["groq_api_key_set"]:
            print(f"[DEBUG] Cannot test Whisper API: {env_status['error_message']}")
            return False
        
        if test_file_path and os.path.exists(test_file_path):
            print(f"[DEBUG] Testing with provided file: {test_file_path}")
            log_audio_file_info(test_file_path)
            
            try:
                client = Groq(api_key=os.getenv("GROQ_API_KEY"))
                with open(test_file_path, "rb") as audio_file:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-large-v3",
                        file=audio_file,
                        response_format="text"
                    )
                print(f"[DEBUG] Groq Whisper API test successful!")
                print(f"[DEBUG] Test transcript: '{transcript[:100]}...'")
                return True
            except Exception as e:
                print(f"[DEBUG] Whisper API test failed: {str(e)}")
                return False
        else:
            print(f"[DEBUG] No test file provided or file doesn't exist")
            return False
            
    except Exception as e:
        print(f"[DEBUG] Whisper API test error: {str(e)}")
        return False