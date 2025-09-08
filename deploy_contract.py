from web3 import Web3
import json
from eth_account import Account
import os
from dotenv import load_dotenv

def deploy_contract():
    # Load environment variables
    load_dotenv()
    
    # Connect to local Ganache network
    w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))
    
    # Check if connected to network
    if not w3.is_connected():
        print("Error: Could not connect to the Ethereum network")
        print("Please make sure Ganache is running on http://127.0.0.1:8545")
        return
    
    # Load contract data
    with open('contracts/DonationTracker.json', 'r') as file:
        contract_data = json.load(file)
    
    # Get the contract ABI and bytecode
    contract_abi = contract_data['abi']
    contract_bytecode = contract_data['bin']
    
    # Get the first account from Ganache (this will be our contract owner)
    account = w3.eth.accounts[0]
    
    # Create contract
    DonationTracker = w3.eth.contract(abi=contract_abi, bytecode=contract_bytecode)
    
    # Deploy contract
    print("Deploying contract...")
    tx_hash = DonationTracker.constructor().transact({
        'from': account,
        'gas': 2000000,
        'gasPrice': w3.eth.gas_price
    })
    
    # Wait for transaction receipt
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    # Get the deployed contract address
    contract_address = tx_receipt.contractAddress
    
    # Update the contract address in the JSON file
    contract_data['address'] = contract_address
    with open('contracts/DonationTracker.json', 'w') as file:
        json.dump(contract_data, file, indent=4)
    
    print(f"Contract deployed successfully!")
    print(f"Contract address: {contract_address}")
    print(f"Transaction hash: {tx_hash.hex()}")
    print(f"Gas used: {tx_receipt.gasUsed}")

if __name__ == '__main__':
    deploy_contract() 