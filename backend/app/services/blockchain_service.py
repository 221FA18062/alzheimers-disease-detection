"""
Blockchain Service — Ganache + Web3.py integration.

Compiles and deploys the PredictionStorage smart contract on first run,
then provides functions to store and verify prediction records on-chain.
"""

import json
import os
import logging
from pathlib import Path

from web3 import Web3
from solcx import compile_standard, install_solc

logger = logging.getLogger(__name__)

# ── Module-level state ────────────────────────────────────────────────────────
_w3 = None               # Web3 instance
_contract = None          # Deployed contract instance
_account = None           # Default account address (Ganache account[0])
_is_available = False     # Whether blockchain is reachable


# ── Paths ─────────────────────────────────────────────────────────────────────
_CONTRACT_DIR = Path(__file__).resolve().parent.parent / "contracts"
_COMPILED_DIR = _CONTRACT_DIR / "compiled"
_SOL_FILE = _CONTRACT_DIR / "PredictionStorage.sol"


def _compile_contract():
    """Compile the Solidity contract and cache the output."""
    _COMPILED_DIR.mkdir(parents=True, exist_ok=True)
    compiled_path = _COMPILED_DIR / "PredictionStorage.json"

    # Return cached if available
    if compiled_path.exists():
        with open(compiled_path, "r") as f:
            return json.load(f)

    # Read source
    source = _SOL_FILE.read_text()

    # Ensure solc 0.8.19 is available
    install_solc("0.8.19")

    compiled_sol = compile_standard(
        {
            "language": "Solidity",
            "sources": {
                "PredictionStorage.sol": {"content": source}
            },
            "settings": {
                "outputSelection": {
                    "*": {
                        "*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]
                    }
                }
            },
        },
        solc_version="0.8.19",
    )

    # Extract ABI and bytecode
    contract_data = compiled_sol["contracts"]["PredictionStorage.sol"]["PredictionStorage"]
    result = {
        "abi": contract_data["abi"],
        "bytecode": contract_data["evm"]["bytecode"]["object"],
    }

    # Cache
    with open(compiled_path, "w") as f:
        json.dump(result, f, indent=2)

    logger.info("Smart contract compiled and cached.")
    return result


def _deploy_contract(contract_data):
    """Deploy the contract to Ganache and return the contract instance."""
    global _account

    Contract = _w3.eth.contract(
        abi=contract_data["abi"],
        bytecode=contract_data["bytecode"],
    )

    # Use first Ganache account
    _account = _w3.eth.accounts[0]

    # Build and send deployment transaction
    tx = Contract.constructor().build_transaction({
        "from": _account,
        "nonce": _w3.eth.get_transaction_count(_account),
        "gas": 3000000,
        "gasPrice": _w3.eth.gas_price,
    })

    tx_hash = _w3.eth.send_transaction(tx)
    tx_receipt = _w3.eth.wait_for_transaction_receipt(tx_hash)

    contract_address = tx_receipt.contractAddress
    logger.info(f"Contract deployed at: {contract_address}")

    # Save address for reference
    address_file = _COMPILED_DIR / "deployed_address.txt"
    address_file.write_text(contract_address)

    return _w3.eth.contract(
        address=contract_address,
        abi=contract_data["abi"],
    )


def init_blockchain(ganache_url: str) -> bool:
    """
    Initialize the blockchain connection.

    Call this once during app startup. If Ganache is not reachable,
    the app continues to work without blockchain features.

    Returns True if blockchain is available.
    """
    global _w3, _contract, _account, _is_available

    if not ganache_url:
        logger.warning("GANACHE_URL not configured. Blockchain features disabled.")
        return False

    try:
        _w3 = Web3(Web3.HTTPProvider(ganache_url))

        if not _w3.is_connected():
            logger.warning(f"Cannot connect to Ganache at {ganache_url}. Blockchain features disabled.")
            _is_available = False
            return False

        logger.info(f"Connected to Ganache at {ganache_url}")

        # Compile and deploy
        contract_data = _compile_contract()
        _contract = _deploy_contract(contract_data)
        _is_available = True

        logger.info("Blockchain service initialized successfully.")
        return True

    except Exception as e:
        logger.error(f"Blockchain initialization failed: {e}")
        _is_available = False
        return False


def is_available() -> bool:
    """Check if blockchain service is available."""
    return _is_available


def _compute_data_hash(prediction_data: dict) -> bytes:
    """
    Compute a keccak256 hash of the prediction data.

    This hash can be used later to verify the integrity of the
    off-chain prediction record.
    """
    # Create a deterministic string from prediction fields
    data_str = (
        f"{prediction_data.get('detected', '')}"
        f"|{prediction_data.get('confidence', '')}"
        f"|{prediction_data.get('severity', '')}"
        f"|{prediction_data.get('image_filename', '')}"
    )
    return _w3.keccak(text=data_str)


def store_prediction(prediction_id: int, prediction_data: dict) -> dict | None:
    """
    Store a prediction record on the blockchain.

    Args:
        prediction_id:  The off-chain database prediction ID
        prediction_data: Dict with keys: detected, confidence, severity, image_filename

    Returns:
        Dict with tx_hash, block_number, contract_address, data_hash
        or None if blockchain is unavailable.
    """
    if not _is_available or _contract is None:
        return None

    try:
        data_hash = _compute_data_hash(prediction_data)

        tx = _contract.functions.storePrediction(
            prediction_id,
            data_hash,
        ).build_transaction({
            "from": _account,
            "nonce": _w3.eth.get_transaction_count(_account),
            "gas": 200000,
            "gasPrice": _w3.eth.gas_price,
        })

        tx_hash = _w3.eth.send_transaction(tx)
        receipt = _w3.eth.wait_for_transaction_receipt(tx_hash)

        result = {
            "tx_hash": receipt.transactionHash.hex(),
            "block_number": receipt.blockNumber,
            "contract_address": _contract.address,
            "data_hash": data_hash.hex(),
            "gas_used": receipt.gasUsed,
        }

        logger.info(
            f"Prediction #{prediction_id} stored on chain. "
            f"TX: {result['tx_hash'][:16]}..."
        )
        return result

    except Exception as e:
        logger.error(f"Blockchain store failed for prediction #{prediction_id}: {e}")
        return None


def verify_prediction(prediction_id: int, prediction_data: dict) -> dict | None:
    """
    Verify a prediction record against the blockchain.

    Returns verification result with match status,
    or None if blockchain is unavailable.
    """
    if not _is_available or _contract is None:
        return None

    try:
        on_chain = _contract.functions.getRecordByPredictionId(prediction_id).call()

        stored_hash = on_chain[1]  # bytes32 dataHash
        expected_hash = _compute_data_hash(prediction_data)

        return {
            "prediction_id": on_chain[0],
            "stored_hash": "0x" + stored_hash.hex(),
            "expected_hash": "0x" + expected_hash.hex(),
            "is_valid": stored_hash == expected_hash,
            "submitted_by": on_chain[2],
            "timestamp": on_chain[3],
            "contract_address": _contract.address,
        }

    except Exception as e:
        logger.error(f"Blockchain verify failed for prediction #{prediction_id}: {e}")
        return None


def get_blockchain_info() -> dict | None:
    """Get general blockchain connection info."""
    if not _is_available or _w3 is None:
        return None

    try:
        return {
            "connected": _w3.is_connected(),
            "network_id": _w3.net.version,
            "block_number": _w3.eth.block_number,
            "contract_address": _contract.address if _contract else None,
            "account": _account,
        }
    except Exception:
        return None
