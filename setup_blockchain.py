import os
import subprocess
import sys
from dotenv import load_dotenv

def check_ganache():
    """Check if Ganache is running"""
    try:
        import requests
        response = requests.get('http://127.0.0.1:8545')
        return response.status_code == 200
    except:
        return False

def setup_blockchain():
    print("Setting up blockchain integration...")
    
    # Check if Ganache is running
    if not check_ganache():
        print("\nError: Ganache is not running!")
        print("Please start Ganache first:")
        print("1. Open Ganache application")
        print("2. Click 'Start' to run a new workspace")
        print("3. Keep Ganache running while using the application")
        return False
    
    # Create contracts directory if it doesn't exist
    if not os.path.exists('contracts'):
        os.makedirs('contracts')
        print("\nCreated 'contracts' directory")
    
    # Compile the contract
    print("\nCompiling smart contract...")
    try:
        subprocess.run([sys.executable, 'compile_contract.py'], check=True)
        print("Contract compiled successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error compiling contract: {e}")
        return False
    
    # Deploy the contract
    print("\nDeploying smart contract...")
    try:
        subprocess.run([sys.executable, 'deploy_contract.py'], check=True)
        print("Contract deployed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error deploying contract: {e}")
        return False
    
    print("\nBlockchain setup completed successfully!")
    print("You can now run the Flask application.")
    return True

if __name__ == '__main__':
    setup_blockchain() 