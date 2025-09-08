import json
import os
from solcx import compile_source, install_solc

def compile_contract():
    # Install solc compiler
    install_solc('0.8.0')
    
    # Read the contract source code
    with open('contracts/DonationTracker.sol', 'r') as file:
        contract_source = file.read()
    
    # Compile the contract
    compiled_sol = compile_source(
        contract_source,
        output_values=['abi', 'bin'],
        solc_version='0.8.0'
    )
    
    # Get the contract interface
    contract_id, contract_interface = compiled_sol.popitem()
    
    # Create the output directory if it doesn't exist
    os.makedirs('contracts', exist_ok=True)
    
    # Save the contract interface to a JSON file
    with open('contracts/DonationTracker.json', 'w') as file:
        json.dump({
            'abi': contract_interface['abi'],
            'bin': contract_interface['bin'],
            'address': '0x0000000000000000000000000000000000000000'  # This will be updated after deployment
        }, file, indent=4)
    
    print("Contract compiled successfully!")

if __name__ == '__main__':
    compile_contract() 