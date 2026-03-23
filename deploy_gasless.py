"""
Status Network Gasless Deployment
Deploy a simple AI Agent Registry contract and execute a gasless transaction.
Chain: Status Network Sepolia (chainId: 1660990954)
"""
import json
import os
import sys
from pathlib import Path
from web3 import Web3
from eth_account import Account
from solcx import compile_standard, install_solc

# Load private key from parent project
env_path = Path(__file__).parent.parent / "synthesis-trading-agent" / ".env"
pk = ""
for line in open(env_path):
    if line.startswith("PRIVATE_KEY="):
        pk = line.split("=", 1)[1].strip()
        break

if not pk:
    print("FATAL: No PRIVATE_KEY found")
    sys.exit(1)

# Status Network Sepolia
RPC = "https://public.sepolia.rpc.status.network"
CHAIN_ID = 1660990954

w3 = Web3(Web3.HTTPProvider(RPC, request_kwargs={"timeout": 30}))
account = Account.from_key(pk)
wallet = account.address

print(f"Connected: {w3.is_connected()}")
print(f"Chain ID: {w3.eth.chain_id}")
print(f"Wallet: {wallet}")
print(f"Balance: {w3.from_wei(w3.eth.get_balance(wallet), 'ether')} ETH")
print(f"Gas Price: {w3.eth.gas_price} (should be 0 for gasless)")
print()

# Simple Solidity contract - AI Agent Trade Logger
CONTRACT_SOURCE = """
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract AIAgentLogger {
    struct TradeLog {
        address agent;
        string action;
        uint256 timestamp;
        string details;
    }
    
    TradeLog[] public logs;
    mapping(address => uint256) public tradeCount;
    
    event TradeLogged(address indexed agent, string action, string details, uint256 timestamp);
    
    function logTrade(string memory action, string memory details) external {
        logs.push(TradeLog({
            agent: msg.sender,
            action: action,
            timestamp: block.timestamp,
            details: details
        }));
        tradeCount[msg.sender]++;
        emit TradeLogged(msg.sender, action, details, block.timestamp);
    }
    
    function getLogCount() external view returns (uint256) {
        return logs.length;
    }
    
    function getLog(uint256 index) external view returns (address, string memory, uint256, string memory) {
        TradeLog memory l = logs[index];
        return (l.agent, l.action, l.timestamp, l.details);
    }
}
"""

print("Installing solc 0.8.19...")
try:
    install_solc("0.8.19")
except Exception:
    pass  # already installed

print("Compiling contract...")
compiled = compile_standard({
    "language": "Solidity",
    "sources": {"AIAgentLogger.sol": {"content": CONTRACT_SOURCE}},
    "settings": {
        "outputSelection": {
            "*": {"*": ["abi", "evm.bytecode.object"]}
        },
        "optimizer": {"enabled": True, "runs": 200}
    }
}, solc_version="0.8.19")

contract_data = compiled["contracts"]["AIAgentLogger.sol"]["AIAgentLogger"]
abi = contract_data["abi"]
bytecode = contract_data["evm"]["bytecode"]["object"]

print(f"Contract compiled. Bytecode: {len(bytecode)} chars")
print()

# Deploy with gasPrice=0, gas=0 (gasless!)
print("=== DEPLOYING CONTRACT (GASLESS) ===")
Contract = w3.eth.contract(abi=abi, bytecode=bytecode)
nonce = w3.eth.get_transaction_count(wallet)

deploy_tx = Contract.constructor().build_transaction({
    "from": wallet,
    "nonce": nonce,
    "gas": 500000,       # gas limit (needed for EVM execution)
    "gasPrice": 0,       # GASLESS - zero cost!
    "chainId": CHAIN_ID,
})

signed = account.sign_transaction(deploy_tx)
tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
print(f"Deploy TX sent: {tx_hash.hex()}")

receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
contract_address = receipt["contractAddress"]
print(f"Contract deployed at: {contract_address}")
print(f"Gas used: {receipt['gasUsed']} (but gasPrice=0, so cost = $0)")
print(f"TX Hash: {receipt['transactionHash'].hex()}")
print()

# Now execute a gasless transaction - log a trade
print("=== LOGGING TRADE (GASLESS) ===")
contract = w3.eth.contract(address=contract_address, abi=abi)
nonce = w3.eth.get_transaction_count(wallet)

log_tx = contract.functions.logTrade(
    "BUY_ETH",
    "AEGIS agent momentum signal: Aero leads Uni by +0.35%, buying ETH on Uniswap V3"
).build_transaction({
    "from": wallet,
    "nonce": nonce,
    "gas": 200000,
    "gasPrice": 0,       # GASLESS!
    "chainId": CHAIN_ID,
})

signed = account.sign_transaction(log_tx)
tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
print(f"Log TX sent: {tx_hash.hex()}")

receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
print(f"Trade logged! TX: {receipt['transactionHash'].hex()}")
print(f"Gas used: {receipt['gasUsed']} (gasPrice=0 = FREE)")
print()

# Verify
count = contract.functions.getLogCount().call()
print(f"Total logs in contract: {count}")
agent, action, ts, details = contract.functions.getLog(0).call()
print(f"Log 0: agent={agent}, action={action}, details={details}")

# Save results
results = {
    "contract_address": contract_address,
    "deploy_tx": receipt["transactionHash"].hex(),
    "log_tx": tx_hash.hex(),
    "chain_id": CHAIN_ID,
    "chain_name": "Status Network Sepolia",
    "gasPrice": 0,
    "wallet": wallet,
}
with open(Path(__file__).parent / "deployment_results.json", "w") as f:
    json.dump(results, f, indent=2)

print()
print("=== DONE ===")
print(f"Contract: {contract_address}")
print(f"Deploy TX (gasless): {receipt['transactionHash'].hex()}")
print(f"Trade log TX (gasless): {tx_hash.hex()}")
print("Both transactions with gasPrice=0 - fully gasless!")
