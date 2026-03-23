# AEGIS Gasless Trade Logger — Status Network

An AI-powered trade logging smart contract deployed gaslessly on Status Network Sepolia. Part of the AEGIS autonomous trading agent ecosystem.

## What It Does

This is a gasless on-chain trade logger that AEGIS (our autonomous trading agent) uses to record trade decisions transparently. Every trade signal — buy, sell, hold — gets logged immutably on-chain with zero gas cost thanks to Status Network's gasless infrastructure.

## Why Status Network?

Traditional trade logging on Ethereum mainnet costs $0.50-$5 per log entry in gas fees. For a high-frequency trading agent making 17+ trades per session, that's $8-85 in logging costs alone — more than our entire trading capital ($8.59).

Status Network's gasless transactions solve this: **every log entry costs $0.00**. This enables radical transparency — logging every single decision, not just the profitable ones.

## Deployment Details

| Item | Value |
|------|-------|
| **Chain** | Status Network Sepolia (chainId: 1660990954) |
| **Contract** | `0xCe5485cb2508498413acfb9bC8197b35a4BDB126` |
| **Deploy TX** | `f5c537614721b011d685ed658b11b6e06c3b1e31e3d83f904ee6a2935b44db76` |
| **Gasless TX** | `afc82bf8383af72aaf6837cc73468f27140706fab21120a776f753f31c8c221c` |
| **Gas Price** | 0 (fully gasless) |
| **Agent Wallet** | `0x86c2C9b1Fc8D9662dA6AFB44541eb5964b5dc424` |

## Contract: AIAgentLogger

```solidity
contract AIAgentLogger {
    struct TradeLog {
        address agent;
        string action;
        uint256 timestamp;
        string details;
    }
    
    function logTrade(string memory action, string memory details) external;
    function getLogCount() external view returns (uint256);
    function getLog(uint256 index) external view returns (address, string, uint256, string);
}
```

## AI Agent Component

This contract is used by **AEGIS** — an autonomous trading agent built on OpenClaw with Claude Opus. The agent:
1. Monitors Uniswap V3 and Aerodrome price divergence on Base
2. Generates momentum signals (Aerodrome-leads-Uniswap)
3. Executes trades on Uniswap V3
4. **Logs every decision gaslessly on Status Network**

The gasless logging means the agent can maintain a complete, immutable audit trail without any gas overhead — critical for autonomous agents that need to prove their decision history.

## How to Run

```bash
pip install web3 py-solc-x eth-account python-dotenv
python deploy_gasless.py
```

Requires a `.env` file with `PRIVATE_KEY` (any wallet — no ETH needed thanks to gasless).

## Part of AEGIS

This is a companion project to [AEGIS: Autonomous Trading Agent](https://github.com/SriramKintada/aegis-trading-agent), our main hackathon submission for The Synthesis.

## Built With
- Python, web3.py, Solidity 0.8.19
- Status Network Sepolia (gasless L2)
- OpenClaw + Claude Opus (AI agent harness)
