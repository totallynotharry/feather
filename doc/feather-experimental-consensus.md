# Feather experimental consensus roadmap

Status: design only; neither administrator minting nor GPU mining is implemented or enabled. Preserve the existing regtest and its wallet data. Feather has no monetary value.

## Administrator minting

Use a new isolated experimental chain with a distinct genesis, network magic, ports and data directory. No upstream DNS or fixed seeds. Commit the administrator compressed secp256k1 public key to the chain definition before genesis is finalized; do not accept a per-node runtime override. The owner generates and retains the private key locally, never in source, CI, RPC logs or chat. Until the public key and monetary limits are agreed, minting remains disabled.

Proposed mechanism: a versioned coinbase authorization committing to a fixed Feather mint domain, genesis hash, previous block hash, height, exact extra issuance amount and ordered payout scripts and amounts. Define canonical serialization and strict signature encoding before implementation. Exclude the signature itself from the signed payload. Require exactly one authorization for positive extra issuance; reject malformed or duplicate authorizations. Binding to parent and height prevents replay on descendants; competing siblings can contain the same authorization but only one can belong to the active chain. Reorgs must reverse issuance through normal UTXO undo. Do not allow a wallet-only balance adjustment or bypass proof of work.

In src/validation.cpp, ConnectBlock currently limits coinbase value to fees plus GetBlockSubsidy (bad-cb-amount). Preserve this check on every existing network. On the new chain only, validate authorization before increasing the permitted reward; use checked arithmetic and MoneyRange for all values, with a defined issuance cap and accounting that survives reorgs and reindex. Specify whether the cap is cumulative gross issuance before coding. Keep ordinary block rewards unchanged unless explicitly specified. RPC and block template support must use the same consensus serialization and never require private keys on mining nodes.

Required tests: ordinary blocks; valid authorized issuance; missing/wrong key; malformed/noncanonical signature; modified payout or amount; wrong genesis, height or parent; duplicate authorization; negative, zero, overflow and cap violations; reorg/reindex; independent nodes agreeing; existing regtest rejecting excess coinbase rewards. Run native unit and functional tests before enabling. Windows compilation alone is not sufficient.

## GPU mining

src/chainparams.cpp currently sets regtest's KAWPOW activation to a far-future value and uses a separate X16R genesis calculation. src/pow.cpp has a no-retarget path and KAWPOW transition logic. Do not change the existing regtest activation. For the isolated chain, define genesis serialization and hash algorithm explicitly, select an achievable but nontrivial target, and verify header serialization, activation boundary, difficulty and mix hash checks across validation, mining templates and external miner submission. Audit global activation-time variables so all processes agree on chain selection. Test valid and invalid mix hashes, targets, boundary timestamps, stale submissions, reorgs and independent nodes. Demonstrate a real GPU-mined block before advertising GPU support.

## Migration and release gates

Back up the existing wallet offline; never point the new chain at its existing data directory. Use a fresh wallet for experiments, and do not reuse any exposed recovery phrase. No public deployment or release. Existing balances are not automatically transferable to a different genesis. Keep the last successful Windows artifact available. Before activation, require native unit and multi-node functional tests plus Windows runtime smoke tests. No consensus code has been changed by this document.
