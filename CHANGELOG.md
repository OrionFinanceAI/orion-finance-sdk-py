# Changelog

All notable changes to `orion-finance-sdk-py` are listed here.
Bootstrap entries were generated from git history around version bumps in `pyproject.toml`;
release-please maintains new sections going forward.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Commit subjects follow [Conventional Commits](https://www.conventionalcommits.org/).

## [2.3.2] - 2026-12-02

- docs: clarify .env gitignore guidance for user repositories
- fix(install): create .env exclusively and skip existing paths or symlinks
- docs: add security notes to README
- fix(install): create .env owner-only before writing keys
- fix(setup): verify SHA-256 of downloaded contract ABIs
- fix(ci): publish only successful push builds of main at the tested commit
- fix(deps): move uv overrides to pyproject and pin soupsieve in docs extra
- fix(deps): pin soupsieve>=4 for CVE-2026-12619x
- chore(deps): weekly dependency update
- fix(deps): update uv.lock

## [2.3.1] - 2026-10-22

- fix(security): bump certifi, pin ruff, and refresh uv lock/tooling
- fix: tighten intent_history bounds and ERC-20 override probing
- fix: pandas 3 ts
- feat: add sell-side execution cost via eth_call state overrides
- chore(deps): bump the minor-and-patch group with 2 updates
- chore(deps): bump web3 from 7.16.0 to 8.0.0
- chore(deps): bump pandas from 2.3.3 to 3.0.5

## [2.3.0] - 2026-10-04

- feat: add transparent intent history and benchmark-relative stats
- fix: stop interactive CLI tests from hanging on exhausted prompts
- fix: harden get_cost shares typing and pin adapter lookup to block
- feat: estimate buy-side execution cost via previewBuy vs oracle
- chore: rephrase notebooks

## [2.2.6] - 2026-09-29

- feat: enrich non-idle submit UX with phase context and opt-in wait
- test: assert historical PIT forwards block 77 and clear stale SASR outputs
- fix: floor negative lag-1 autocorrelation in the SASR track record

## [2.2.5] - 2026-09-29

- feat: pin abis-v2.7.10, add share-claim methods, and bump to 2.2.5
- feat: support historical PIT vault valuation and resilient price history
- fix: skip transparent submitIntent when onchain intent is unchanged

## [2.2.4] - 2026-09-18

- docs: clarify fee-model update cooldown in CLI and SDK

## [2.2.3] - 2026-09-15

- fix: scale PIT TVL by token and underlying decimals
- fix: load .env before chain and RPC selection in write Web3 connect

## [2.2.2] - 2026-09-14

- fix: resolve OrionConfig address from RPC chain ID, closes #110

## [2.2.1] - 2026-09-12

- release: bump to 2.2.1
- feat: set mainnet OrionConfig address in chain registry
- chore(deps): bump @orion-finance/protocol to abis-v2.7.6
- chore(deps): bump default ABI tag to abis-v2.7.5
- test: fix session bar and mainnet OrionConfig env isolation
- chore(deps): weekly dependency and Actions maintenance
- fix: use chain-scoped SEPOLIA_RPC_URL / MAINNET_RPC_URL; drop bare RPC_URL
- feat(cli): prompt and lock console network for the session
- feat(cli): add --chain / CHAIN selection for sepolia and mainnet
- feat: add mainnet chain registry placeholder
- fix: call vault ACL views with from=vault as msg.sender
- feat: add IntentSession for modular skfolio fit → submit
- fix: require chain-specific OrionConfig env
- chore(deps): bump typer in the minor-and-patch group
- fix: normalize addresses to EIP-55 and expose holder/transfer ACL in console
- fix: annotate _acl_allows *call_args
- fix: raise TransactionFailedError and resolve ACL getters by name
- fix: harden workflows and ACL tx/error handling
- refactor: load ACL interface ABIs instead of inline fragments
- chore: pr template
- chore(deps): update dependencies

## [2.2.0] - 2026-09-03

- feat: pin abis-v2.7.2 and send holder/transfer ACL on createVault
- fix: harden stats/RPC edge cases and raise unit coverage

## [2.1.2] - 2026-08-24

- fix: cut share-price sampling RPC load and add stats analytics
- chore(deps): bump pytest from 8.4.2 to 9.1.1
- chore(deps): bump numpy from 1.26.4 to 2.4.6
- test: fork Sepolia with Anvil instead of Ape/Hardhat
- docs: document console, universe, and Sepolia twin mapping
- docs: index
- chore(deps): bump @nomicfoundation/hardhat-toolbox from 6.1.0 to 7.0.0

## [2.1.1] - 2026-08-18

- feat: fall back to public Ethereum RPCs for execution cost estimates
- test: raise execution-cost coverage with mocked Uniswap RPC
- fix(costs): reject preloaded snapshots that do not match the registry pool
- test: pin cost timestamps to the mocked block header date
- fix: align cost timestamps, sell underfill errors, and ERC-20 symbol() typing
- test: cover UTC midnight dates, non-finite sizes, and bytes32 symbol fallback
- fix(erc20): retry symbol() with bytes32 when string ABI decoding fails
- fix(costs): reject future dates, non-finite sizes, and mismatched historical pool snapshots
- fix(uniswap_v3): include current tick, fail sell underfills, and convert size via to_base_units
- docs: note MAINNET_RPC_URL is required when constructing ExecutionCostEstimator without rpc_url
- fix: logs, try catch logic
- chore(deps): bump dotenv in the minor-and-patch group across 1 directory
- chore(deps): bump the minor-and-patch group across 1 directory with 2 updates

## [2.1.0] - 2026-08-18

- feat: estimate Uniswap v3 execution cost via get_cost
- feat: group the interactive menu and unify transaction, error, and confirm panels
- feat: convert CLI deposit amounts from human units using on-chain decimals
- chore: fix CI

## [2.0.1] - 2026-08-12

- feat: polish CLI with Rich console UI and rename submit-order to submit-intent
- chore: CI
- feat: volume fee to netting fee

## [2.0.0] - 2026-08-12

- feat: add Orion HPKE, add encrypted vault + role APIs, closes #90
- chore: add Stupidtech Sepolia endpoint to default public RPC cascade
- chore(deps): bump pyarrow from 24.0.0 to 25.0.0

## [1.5.0] - 2026-08-09

- feat: add admin twin asset address map and bump to 1.5.0
- docs: notebook logs

## [1.4.1] - 2026-07-25

- docs: add investment universe research notebook with excess returns and skfolio
- docs: slim README and restyle sdk.orionfinance.ai landing for Orion brand
- feat: add PriceAdapterRegistry.price_history for whitelisted asset screens
- docs: notebook quickstarter
- feat: add vault metadata and get_intent reads for manager/LP analytics

## [1.4.0] - 2026-07-24

- chore: bump
- feat: vault share price history, at-block reads, and public RPC fallback, closes #5
- feat: PIT prices via PriceAdapterRegistry and portfolio %TVL, closes #71
- chore(deps): bump the minor-and-patch group across 1 directory with 7 updates
- chore(deps): bump pyarrow from 23.0.1 to 24.0.0
- fix: networks.active_provider
- fix: minor params
- chore: run corepack
- feat: add more tests for contracts.py
- fix: avoid echocing the secret key
- fix: conflicting node versions
- fix: fork test config
- chore: protect against supply chain attacks
- fix: LLM docs to include verbose docs about the API
- chore: hide private keys during installation
- TxReceipt and LogReceipt as TypedDicts
- chore(deps): bump prettier in /js in the minor-and-patch group
- chore(deps): bump the minor-and-patch group across 1 directory with 4 updates
- chore(deps): bump esbuild in /js in the minor-and-patch group
- chore: bump
- chore(deps): bump pyarrow from 19.0.1 to 23.0.1
- chore(deps): bump the minor-and-patch group with 3 updates
- Remove vault type from deploy command

## [1.3.1] - 2026-03-25

- chore: bump
- chore: coverage

## [1.3.0] - 2026-03-22

- feat: general purpose intent API, closes #7
- feat: host sh install script
- chore: install docs dependency with make
- fix: append the export PATH=... line to ~/.bashrc
- chore: use jq as default install parser
- fix: formatting
- chore: hide env while pasting in teminal
- chore: configure ty fast Python type checker and LSP
- chore: update docs

## [1.2.2] - 2026-03-16

- docs: index sdk
- feat: default RPCs and inut for priv keys when installing
- feat: add one-line installer script
- chore(deps): bump the minor-and-patch group across 1 directory with 2 updates
- chore(deps): bump the minor-and-patch group across 1 directory with 3 updates
- chore: bump python support versions
- chore: refine readme
- chore: update readme
- fix: Update README.md
- chore: Update README.md
- chore: branding on docs
- chore: cleanup dead code
- fix: CI to not skip fork tests
- chore: match regex
- fix: non zero gas limit
- fix: one single node for fork tests
- test: TestLoadContractAbi
- chore: verbose doc string
- chore: cleanup and nitpicks
- chore: view-call helper

## [1.2.1] - 2026-02-17

- chore: bump package version
- fix: ci env
- fix: CI
- fix: ci
- fix: CI fork
- chore: configure sepolia fork in CI and full test suite
- chore(deps): bump the minor-and-patch group with 2 updates
- chore(deps): bump @zama-fhe/relayer-sdk
- feat: coverage sepolia tests
- feat: more config, LO functional sepolia forking tests
- feat: vault_pending_ops
- feat: sepolia fork tests for  Intent Decimals, Whitelist checks, fee, cooldown, vault checks, etc
- feat: OrionConfig sepolia functional fork test
- chore: configured ape with hardhat
- feat: ape testing config
- fix: PR review
- fix: getAllWhitelistedAssetNames
- fix: bump ABIs
- chore: _execute_vault_tx helper
- fix: typing
- fix: add decimals to pending vault fees
- fix: quickstart import

## [1.2.0] - 2026-02-09

- docs: landing documentation page
- chore(deps): bump the minor-and-patch group with 2 updates
- chore(deps): bump esbuild in /js in the minor-and-patch group
- feat: whitelisted asset names are fetched onchain
- refactor: update OrionConfig properties,  remove OrionEncryptedVault and related logic;
- chore: explicit error message for non whitelisted manager
- chore: strategist_address from env variable to create_orion_vault input
- fix: HTML tittle
- fix: remove fuzzer
- fix: graceully fail offchain for vault name and symbol
- chore(deps): bump the minor-and-patch group with 2 updates
- chore(deps): bump @zama-fhe/relayer-sdk
- chore(deps): bump sphinx from 8.2.3 to 9.0.4
- chore(deps): bump the minor-and-patch group with 2 updates
- chore(deps): bump prettier in /js in the minor-and-patch group
- fix: no banner using cli

## [1.1.1] - 2026-01-22

- feat: whitelisted assets in console/cli
- chore: PR review
- fix: sdk docs logo link
- fix: minor
- fix: test params
- fix: tests
- revert: encrypted vault changes
- fix: docs link
- fix: fee checks after input
- chore: add pending_vault_fees getter
- chore: removed curator instances
- fix: weight in intent
- fix: address syncing for validation
- fix: CLI bugs
- docs: Sepolia-compabile intent
- docs: css
- fix: raise SystemNotIdleError
- fix: pager behavior optional

## [1.1.0] - 2026-01-21

- chore: bump
- chore(deps): bump myst-parser from 4.0.1 to 5.0.0
- chore(deps): bump ruff in the minor-and-patch group
- chore(deps): bump prettier in /js in the minor-and-patch group
- chore: cleanup
- chore: checks for system idle
- chore: added favicon icon in the docs
- edited README.md
- feat: interactive CLI and tests
- fix: default vault set to transparent
- fix: restore entry_point and update fee_type help
- fix: regenerate CNAME in ci
- chore: keep CNAME in main branch
- fix: contraint sdk version in docs
- docs: manager docs centralization
- chore: docs to gh-pages branch
- chore: remove concurrency
- chore: bump actions versions
- chore: actions/upload-artifact@v6
- chore: explicit secrets

## [1.0.2] - 2026-01-13

- chore: docs deployment trigger

## [1.0.1] - 2026-01-13

- fix: docs workflow
- chore(deps): bump the minor-and-patch group with 7 updates
- chore(deps): bump pytest-cov from 6.3.0 to 7.0.0
- chore(deps): bump pytest from 8.3.5 to 9.0.2
- chore(deps): bump the minor-and-patch group in /js with 3 updates

## [1.0.0] - 2026-01-13

- fix: encrypted vault test:
- chore: PR nitpicks
- fix: deployment config
- chore: deployment config setup
- fix: chain ID handling logic
- ci: allow docs deployment from dev branches
- fix: package issues
- chore: update workflow triggers for documentation deployment
- chore: enhance build process with documentation checks and updates
- docs: add custom theme files
- fix: VAULT_DEPLOYER_PRIVATE_KEY` to `MANAGER_PR  IVATE_KEY
- chore: prettifying docs
- chore: good looking cli logs
- chore: docs page css
- docs: documentation infrastructure

## [0.6.0] - 2026-01-10

- chore:  SDK version bumped to 0.6.0
- feat: get_investment_universe
- feat: manager_intent_decimals
- feat: can_request_deposit
- test: entry point tests for main
- feat: added hardcoded vaules to types and implemented Share Price Viewer function
- chore: formatting
- test: comprehensive test coverage for updated contracts module Add tests for LiquidityOrchestrator properties.
- feat: Contracts Update 1.1. Update contracts to Protocol v1.2.1. 1.2. Align contract and variable nomenclature with the new protocol standard.
- chore: abi to fetch LO
- fix: management fee bug
- chore: remove protocol directory from tracking and ignore it
- test: comprehensive tests for contracts: OrionConfig, VaultFactory, OrionVault,OrionTransparentVault, and OrionEncryptedVault.
- chore: function nomenclature changes as per protocol
- chore: bumped default py version for uv
- chore: fetching ABIs from protocol releases

## [0.5.1] - 2026-01-08

- chore: coverage dependencies
- chore: codecov
- chore: dependabot

## [0.5.0] - 2026-01-03

- chore: rename package imports
- chore: rename package
- feat: updateFeeModel
- feat: update-curator
- chore: bump relayer

## [0.4.3] - 2025-09-21

- chore: bump contracts, freeze abis

## [0.4.2] - 2025-09-11

- fix: readme
- fix: int requirement for smart contracts
- fix: performance and management fees; user sets percentage -> transform to basis points before vault deployment
- chore: logs, closes #14
- docs: verbose error log
- feat: expose contract helpers at package root for notebook usage
- chore: clarify .env setup

## [0.4.1] - 2025-08-28

- docs: update README repo to match new installation from pip. Link to docs from README.
- chore: fix ci
- fix: uv lock
- fix: codestyle
- fix: codestyle

## [0.4.0] - 2025-08-25

- feat: bundle js package into pypi release
- feat: subprocess payload setup

## [0.3.3] - 2025-08-24

- feat: python>js>zama>js>python>ethereum
- feat: explicit env variables management
- fix: include abis in pypi distribution
- chore: poc subprocess + stdout for python/javascript integration
- chore: license docs

## [0.3.2] - 2025-08-23

- chore: BSD 3-Clause License

## [0.3.1] - 2025-08-23

- fix: handle gracefully missing npm sdk
- feat: pypi release, closes #8
- chore: rename for pypi
- feat: intent submission API integration

## [0.3.0] - 2025-08-22

- chore: src refacto
- fix: env
- fix: README.md
- chore: README
- feat: plaintext intent submission, closes #6
- feat: protocol-parity checks for factory
- feat: encrypted vaults support
- feat: deploy transparent vault, closes #9
- chore: deprecate tenseal, closes #3

## [0.2.0] - 2025-08-14

- fix: env file example
- chore: addresses
- fix: Sdk shall be agnostic of the portfolio management pipeline
- docs: readme
- chore: upgradable contracts feature parity
- chore: docs
- fix: contracts api
- fix: dev abis
- fix: factory api
- feat:  move Abis into setup/toml for pypi distribution support.
- fix: contracts API
- feat: encrypted intent subcommand
- feat: deploy_orion_vault, return decoded logs
- feat: deploy_orion_vault, return decoded logs
- feat: use object to represent contracts
- docs: badge path
- chore: Create LICENSE

## [0.1.1] - 2025-06-14

- feat: separate contracts / python sdk repos

<!-- Bootstrap from git history; newer entries are written by release-please. -->
