# Evidence notes

## File identity

The source was the full TP8183-B01T-Foundry-01 return ZIP with SHA-256 `27489c9615c9ba70312338d0a1dd86aa1bb25485786cb21d211ca11bd6b1e407`. This checksum belongs to the original submission. The smaller review packet has a separate checksum.

The two run folders here contain selected files copied byte for byte. `input/testplan/inputs.json` and `freeze/toolchain.json` are also unchanged. The two CSV indexes and the English notes are derived review material. `SHA256SUMS` covers the contents of this packet except itself. `FULL-ARCHIVE.sha256` separately covers all 359 files of the original extracted submission, including its two manifests. The original outer manifest has 357 valid entries and omits the inner manifest. A corrected internal manifest would have 358 entries, excluding itself.

| Artifact | SHA-256 |
|---|---|
| Published v0.4 reference ZIP | `00cd200197816de748c22fe85841aab4f509a2e095415442cb4f237c26cacbd6` |
| Pinned ACPCore.sol | `e9d077e112addd07c1adab8807c9541399cfb459e9790e37c87b7ee8da7b977d` |
| Canonical steps, both runs | `426bace08e92bd245b53053aa3cc60cfe2d47f66895373371bcea6b2b92d2add` |
| Canonical admissions, both runs | `aa0e11f956a942e5e49ec9228d8579911bc7275cc095f909075f6ac1b9167e90` |

The original project includes 12 OpenZeppelin Solidity files and three from the fork. The test logs differ in duration. The full submission also shows differences in the order of build diagnostics and the temporary paths in generator logs. These differences leave the canonical outputs and raw job records unchanged.

## Compiler identification

Both submissions report solc 0.8.24, commit e11b9ed9, for macOS. Their recorded binaries have distinct SHA-256 values.

| Submission | SHA-256 recorded in the archive | Published match |
|---|---|---|
| Full submission | `1cb1bfc4cdf6873ebf36dc65317a8a0614096b9c2bcca5bb1f70d57d319c50a6` | [Alloy macOS arm64 list](https://github.com/alloy-rs/solc-builds/blob/e4b80d33bc4d015b2fc3583e217fbf248b2014e1/macosx/aarch64/list.json#L3-L6) |
| Earlier partial submission | `cc2d44c706905ccc382f484625dff61d741e0c24232d226f139a6835fc644f3f` | [Solidity macOS distribution](https://github.com/argotorg/solc-bin/blob/gh-pages/macosx-amd64/list.json#L994-L999) |

[Foundry's lockfile](https://github.com/foundry-rs/foundry/blob/b0a9dd9ceda36f63e2326ce530c10e6916f4b8a2/Cargo.lock#L9921-L9924) selects svm-rs 0.5.22. Its [macOS version constants and source](https://github.com/alloy-rs/svm-rs/blob/v0.5.22/crates/svm-rs/src/releases.rs#L38-L44) and [selection rule](https://github.com/alloy-rs/svm-rs/blob/v0.5.22/crates/svm-rs/src/releases.rs#L327-L333) include 0.8.24 in the native arm64 range. That is consistent with the full submission. Its runner accepts an explicit compiler path before checking local candidates and does not enforce a binary digest before each build. The original assignment specified the version. A separate continuation for the earlier Mac run pinned the other digest.

These comparisons identify published builds matching the recorded digests. The installation history and the executable used by each process cannot be reconstructed from the archive. The recorded ACPCore creation and runtime-template digests agree across submissions. This comparison does not establish compiler equivalence for other contracts.

## Limits of the records

1. The harness recorded `abi.encode(uint8(status), expiredAt, block.timestamp)` for each read. The third word comes from the harness. Both job fields and the recorded time agree with the traces, including the Reader calls and time changes. The other six job fields can be checked in decoded form. The 96-byte summary cannot serve as the original ABI return. A strict raw-data submission requires a new capture. Re-encoding the decoded fields would yield derived evidence.
2. Each log labels the seven failed admissions `new SafeERC20`. The archived source calls the evaluator constructor and the observed bytes decode to the planned refusal. The zero address in the catch branch is a placeholder. It provides no separate check on deployed code. Foundry's [CREATE handling](https://github.com/foundry-rs/foundry/blob/b0a9dd9ceda36f63e2326ce530c10e6916f4b8a2/crates/evm/traces/src/identifier/local.rs#L146-L187) and [approximate bytecode matching](https://github.com/foundry-rs/foundry/blob/b0a9dd9ceda36f63e2326ce530c10e6916f4b8a2/crates/evm/traces/src/identifier/local.rs#L90-L128) make a display mismatch plausible. Its exact cause remains unverified.
3. The review examined archived evidence and reran the original Python checks. A new post-extraction Forge replay and external review remain separate steps.

## Optional checks on the original submission

Only use this section if you also hold the original full return. Extract that ZIP next to `review-v2` and enter the original return's root directory. Run the following with Python 3.10 or later. The commands use the unmodified original auditor. The review packet alone contains no runner or auditor.

```sh
set -eu
shasum -a 256 -c ../review-v2/FULL-ARCHIVE.sha256
shasum -a 256 -c SHA256SUMS
(cd input && shasum -a 256 -c SHA256SUMS)
python3 -I -B input/tools/check_inputs.py
python3 -I -B input/tools/audit.py "$PWD/run-1"
python3 -I -B input/tools/audit.py "$PWD/run-2"
cmp run-1/steps.jsonl run-2/steps.jsonl
cmp run-1/admission.jsonl run-2/admission.jsonl
```
