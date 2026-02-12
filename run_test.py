"""Simple runner"""
import subprocess
result = subprocess.run(['python', 'test_blockchain_endpoints.py'], capture_output=True, text=True)
print(result.stdout)
if result.stderr:
    print("\nSTDERR:", result.stderr)


