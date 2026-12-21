// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title Alzheimer Prediction Storage
 * @notice Stores immutable prediction records on-chain for tamper-proof audit trail.
 * @dev    Each prediction is stored as a struct with a keccak256 data hash,
 *         the submitter address, and a block timestamp.
 */
contract PredictionStorage {

    struct PredictionRecord {
        uint256 predictionId;    // Off-chain DB primary key
        bytes32 dataHash;        // keccak256(detected | confidence | severity | image_filename)
        address submittedBy;     // Address that submitted the record
        uint256 timestamp;       // Block timestamp
    }

    // All records, indexed sequentially
    PredictionRecord[] public records;

    // Map off-chain prediction ID → on-chain record index
    mapping(uint256 => uint256) public predictionIndex;

    // Emitted when a new prediction is stored
    event PredictionStored(
        uint256 indexed onChainId,
        uint256 indexed predictionId,
        bytes32 dataHash,
        address submittedBy,
        uint256 timestamp
    );

    /**
     * @notice Store a prediction record on-chain.
     * @param _predictionId  The off-chain database prediction ID
     * @param _dataHash      keccak256 hash of the prediction data
     */
    function storePrediction(
        uint256 _predictionId,
        bytes32 _dataHash
    ) external {
        uint256 onChainId = records.length;

        records.push(PredictionRecord({
            predictionId: _predictionId,
            dataHash: _dataHash,
            submittedBy: msg.sender,
            timestamp: block.timestamp
        }));

        predictionIndex[_predictionId] = onChainId;

        emit PredictionStored(
            onChainId,
            _predictionId,
            _dataHash,
            msg.sender,
            block.timestamp
        );
    }

    /**
     * @notice Retrieve a record by its on-chain index.
     */
    function getRecord(uint256 _onChainId)
        external
        view
        returns (
            uint256 predictionId,
            bytes32 dataHash,
            address submittedBy,
            uint256 timestamp
        )
    {
        require(_onChainId < records.length, "Record does not exist");
        PredictionRecord storage r = records[_onChainId];
        return (r.predictionId, r.dataHash, r.submittedBy, r.timestamp);
    }

    /**
     * @notice Retrieve a record by its off-chain prediction ID.
     */
    function getRecordByPredictionId(uint256 _predictionId)
        external
        view
        returns (
            uint256 predictionId,
            bytes32 dataHash,
            address submittedBy,
            uint256 timestamp
        )
    {
        uint256 idx = predictionIndex[_predictionId];
        require(idx < records.length, "Record does not exist");
        PredictionRecord storage r = records[idx];
        require(r.predictionId == _predictionId, "Record mismatch");
        return (r.predictionId, r.dataHash, r.submittedBy, r.timestamp);
    }

    /**
     * @notice Total number of records stored.
     */
    function totalRecords() external view returns (uint256) {
        return records.length;
    }
}
