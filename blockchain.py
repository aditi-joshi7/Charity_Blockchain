from web3 import Web3
import json
from datetime import datetime
import os
from dotenv import load_dotenv

class BlockchainManager:
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Connect to local Ethereum node
        self.w3 = Web3(Web3.HTTPProvider(os.getenv('ETHEREUM_NODE_URL', 'http://127.0.0.1:8545')))
        
        # Initialize contract data
        self.contract_abi = None
        self.contract_address = None
        self.contract = None
        
        # Try to load contract data
        self._load_contract_data()
    
    def _load_contract_data(self):
        """Load contract ABI and address from JSON file"""
        try:
            contract_path = 'contracts/DonationTracker.json'
            if not os.path.exists(contract_path):
                print(f"Warning: Contract file not found at {contract_path}")
                print("Please run 'python compile_contract.py' to compile the contract")
                print("Then run 'python deploy_contract.py' to deploy the contract")
                return
            
            with open(contract_path, 'r') as f:
                contract_json = json.load(f)
                self.contract_abi = contract_json['abi']
                self.contract_address = contract_json['address']
                
                if self.contract_address == '0x0000000000000000000000000000000000000000':
                    print("Warning: Contract address not set")
                    print("Please run 'python deploy_contract.py' to deploy the contract")
                    return
                
                # Initialize contract
                self.contract = self.w3.eth.contract(
                    address=self.contract_address,
                    abi=self.contract_abi
                )
                
                print(f"Successfully loaded contract at address: {self.contract_address}")
        except Exception as e:
            print(f"Error loading contract data: {str(e)}")
    
    def is_ready(self):
        """Check if the blockchain manager is properly initialized"""
        return self.contract is not None and self.contract_address is not None
    
    def create_campaign(self, campaign_id, title, description, target_amount, deadline, beneficiary_address):
        """Create a new campaign on the blockchain"""
        if not self.is_ready():
            print("Blockchain manager not ready. Please compile and deploy the contract first.")
            return False
            
        try:
            # Convert deadline to Unix timestamp
            deadline_timestamp = int(datetime.strptime(deadline, '%Y-%m-%d').timestamp())
            
            # Create campaign transaction
            tx_hash = self.contract.functions.createCampaign(
                campaign_id,
                title,
                description,
                self.w3.to_wei(target_amount, 'ether'),
                deadline_timestamp,
                beneficiary_address
            ).transact()
            
            # Wait for transaction receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return tx_receipt['status'] == 1
        except Exception as e:
            print(f"Error creating campaign: {str(e)}")
            return False

    def make_donation(self, category, campaign_id, amount, anonymous=False):
        """Make a donation to a campaign"""
        if not self.is_ready():
            print("Blockchain manager not ready. Please compile and deploy the contract first.")
            return False
            
        try:
            # Convert amount to Wei
            amount_wei = self.w3.to_wei(amount, 'ether')
            
            # Create donation transaction
            tx_hash = self.contract.functions.makeDonation(
                category,
                campaign_id,
                anonymous
            ).transact({'value': amount_wei})
            
            # Wait for transaction receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return tx_receipt['status'] == 1
        except Exception as e:
            print(f"Error making donation: {str(e)}")
            return False

    def get_campaign_details(self, campaign_id):
        """Get details of a campaign"""
        if not self.is_ready():
            print("Blockchain manager not ready. Please compile and deploy the contract first.")
            return None
            
        try:
            campaign = self.contract.functions.getCampaign(campaign_id).call()
            return {
                'title': campaign[0],
                'description': campaign[1],
                'target_amount': self.w3.from_wei(campaign[2], 'ether'),
                'current_amount': self.w3.from_wei(campaign[3], 'ether'),
                'active': campaign[4],
                'deadline': datetime.fromtimestamp(campaign[5]).strftime('%Y-%m-%d'),
                'beneficiary': campaign[6]
            }
        except Exception as e:
            print(f"Error getting campaign details: {str(e)}")
            return None

    def get_donation_details(self, donation_id):
        """Get details of a specific donation"""
        if not self.is_ready():
            print("Blockchain manager not ready. Please compile and deploy the contract first.")
            return None
            
        try:
            donation = self.contract.functions.getDonation(donation_id).call()
            return {
                'donor': donation[0],
                'amount': self.w3.from_wei(donation[1], 'ether'),
                'category': donation[2],
                'timestamp': datetime.fromtimestamp(donation[3]).strftime('%Y-%m-%d %H:%M:%S'),
                'anonymous': donation[4],
                'campaign_id': donation[5]
            }
        except Exception as e:
            print(f"Error getting donation details: {str(e)}")
            return None

    def get_campaign_total(self, campaign_id):
        """Get total amount raised for a campaign"""
        if not self.is_ready():
            print("Blockchain manager not ready. Please compile and deploy the contract first.")
            return 0
            
        try:
            total = self.contract.functions.getCampaignTotal(campaign_id).call()
            return self.w3.from_wei(total, 'ether')
        except Exception as e:
            print(f"Error getting campaign total: {str(e)}")
            return 0

    def get_total_donations(self):
        """Get total number of donations"""
        if not self.is_ready():
            print("Blockchain manager not ready. Please compile and deploy the contract first.")
            return 0
            
        try:
            return self.contract.functions.getTotalDonations().call()
        except Exception as e:
            print(f"Error getting total donations: {str(e)}")
            return 0

    def get_all_campaigns(self):
        """Get all campaign IDs"""
        if not self.is_ready():
            print("Blockchain manager not ready. Please compile and deploy the contract first.")
            return []
            
        try:
            return self.contract.functions.getAllCampaignIds().call()
        except Exception as e:
            print(f"Error getting all campaigns: {str(e)}")
            return []

    def withdraw_funds(self, campaign_id):
        """Withdraw funds from a completed campaign"""
        if not self.is_ready():
            print("Blockchain manager not ready. Please compile and deploy the contract first.")
            return False
            
        try:
            tx_hash = self.contract.functions.withdrawFunds(campaign_id).transact()
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return tx_receipt['status'] == 1
        except Exception as e:
            print(f"Error withdrawing funds: {str(e)}")
            return False 