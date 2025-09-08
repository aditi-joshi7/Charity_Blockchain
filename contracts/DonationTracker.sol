// SPDX-License-Identifier: MIT
pragma solidity ^0.8.29;

contract DonationTracker {
    // Struct to store donation information
    struct Donation {
        address donor;
        uint256 amount;
        string category;
        uint256 timestamp;
        bool anonym;
        string campaignId;
    }

    // Struct to store campaign information
    struct Campaign {
        string title;
        string description;
        uint256 targetAmount;
        uint256 currentAmount;
        bool active;
        uint256 deadline;
        address beneficiary;
    }

    // Mapping to store all donations
    mapping(uint256 => Donation) public donations;
    uint256 public donationCount;

    // Mapping to store all campaigns
    mapping(string => Campaign) public campaigns;
    string[] public campaignIds;

    // Events
    event DonationReceived(
        address indexed donor,
        uint256 amount,
        string category,
        string campaignId
    );
    event CampaignCreated(
        string indexed campaignId,
        string title,
        uint256 targetAmount
    );
    event CampaignCompleted(string indexed campaignId);
    event FundsWithdrawn(string indexed campaignId, uint256 amount);

    // Modifier to ensure only the contract owner can perform certain actions
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can perform this action");
        _;
    }

    // Contract owner
    address public owner;

    constructor() {
        owner = msg.sender;
    }

    // Function to create a new campaign
    function createCampaign(
        string memory _campaignId,
        string memory _title,
        string memory _description,
        uint256 _targetAmount,
        uint256 _deadline,
        address _beneficiary
    ) public onlyOwner {
        require(_deadline > block.timestamp, "Deadline must be in the future");
        require(_targetAmount > 0, "Target amount must be greater than 0");

        campaigns[_campaignId] = Campaign({
            title: _title,
            description: _description,
            targetAmount: _targetAmount,
            currentAmount: 0,
            active: true,
            deadline: _deadline,
            beneficiary: _beneficiary
        });

        campaignIds.push(_campaignId);
        emit CampaignCreated(_campaignId, _title, _targetAmount);
    }

    // Function to make a donation
    function makeDonation(
        string memory _category,
        string memory _campaignId,
        bool _anonymous
    ) public payable {
        require(msg.value > 0, "Donation amount must be greater than 0");
        require(campaigns[_campaignId].active, "Campaign is not active");
        require(
            block.timestamp <= campaigns[_campaignId].deadline,
            "Campaign deadline has passed"
        );

        Campaign storage campaign = campaigns[_campaignId];
        campaign.currentAmount += msg.value;

        // Store the donor address based on anonymity preference
        address donorAddress = _anonymous ? address(0) : msg.sender;

        donations[donationCount] = Donation({
            donor: donorAddress,
            amount: msg.value,
            category: _category,
            timestamp: block.timestamp,
            anonym: _anonymous,
            campaignId: _campaignId
        });

        donationCount++;

        emit DonationReceived(msg.sender, msg.value, _category, _campaignId);

        // Check if campaign target is reached
        if (campaign.currentAmount >= campaign.targetAmount) {
            campaign.active = false;
            emit CampaignCompleted(_campaignId);
        }
    }

    // Function to get campaign details
    function getCampaign(string memory _campaignId)
        public
        view
        returns (
            string memory title,
            string memory description,
            uint256 targetAmount,
            uint256 currentAmount,
            bool active,
            uint256 deadline,
            address beneficiary
        )
    {
        Campaign memory campaign = campaigns[_campaignId];
        return (
            campaign.title,
            campaign.description,
            campaign.targetAmount,
            campaign.currentAmount,
            campaign.active,
            campaign.deadline,
            campaign.beneficiary
        );
    }

    // Function to get donation details
    function getDonation(uint256 _donationId)
        public
        view
        returns (
            address donor,
            uint256 amount,
            string memory category,
            uint256 timestamp,
            bool anonym,
            string memory campaignId
        )
    {
        Donation memory donation = donations[_donationId];
        return (
            donation.donor,
            donation.amount,
            donation.category,
            donation.timestamp,
            donation.anonym,
            donation.campaignId
        );
    }

    // Function to withdraw funds from a completed campaign
    function withdrawFunds(string memory _campaignId) public onlyOwner {
        Campaign storage campaign = campaigns[_campaignId];
        require(!campaign.active, "Campaign is still active");
        require(
            campaign.currentAmount >= campaign.targetAmount,
            "Campaign target not reached"
        );

        uint256 amount = campaign.currentAmount;
        campaign.currentAmount = 0;

        (bool success, ) = campaign.beneficiary.call{value: amount}("");
        require(success, "Transfer failed");

        emit FundsWithdrawn(_campaignId, amount);
    }

    // Function to get total donations for a campaign
    function getCampaignTotal(string memory _campaignId)
        public
        view
        returns (uint256)
    {
        return campaigns[_campaignId].currentAmount;
    }

    // Function to get total number of donations
    function getTotalDonations() public view returns (uint256) {
        return donationCount;
    }

    // Function to get all campaign IDs
    function getAllCampaignIds() public view returns (string[] memory) {
        return campaignIds;
    }
} 