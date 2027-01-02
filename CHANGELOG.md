# Changelog

All notable changes to `orion-finance-sdk-py` are listed here.
Bootstrap entries were generated from git history around version bumps in `pyproject.toml`;
release-please maintains new sections going forward.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Commit subjects follow [Conventional Commits](https://www.conventionalcommits.org/).

## [2.5.0](https://github.com/OrionFinanceAI/orion-finance-sdk-py/compare/v2.4.2...v2.5.0) (2027-01-02)


### Features

* **abis:** pin protocol ABIs to abis-v2.9.2 ([aaacde1](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/aaacde18f60337847c5272abd772b7118ad51ddf))
* pin protocol ABIs to 2.9.2 and update the transfer ACL check ([3f908c7](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/3f908c78738c07af41775fbfd815e93a71eb2812))


### Bug Fixes

* call canTransferShares with from, to, value, and data ([7c1b569](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7c1b569767d6621ceaa34f8c7d5529b30b118507))
* **deps:** override docutils to 0.23.1 for CVE-2026-144963 ([7235cec](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7235cec1631ba97923aa87df4a67cc5496ebabbb))

## [2.4.2](https://github.com/OrionFinanceAI/orion-finance-sdk-py/compare/v2.4.1...v2.4.2) (2026-12-29)


### Bug Fixes

* check deposit and holder ACLs at the same block ([a75b706](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/a75b706cfbf7897cee5565b00c1c8497ab2c9c9d))
* compute share price with the sdk-ts totalAssets/totalSupply formula ([571da25](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/571da25640189eb8a2ce2615202e36ad7bdc1664))
* evaluate web3 gas-price strategies against the real transaction ([e5ca8cc](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/e5ca8cc308121d3e6a485b6f09dda7d07b98589b))
* match sdk-ts gas buffer and share price ([279a1fc](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/279a1fc43cac9cb5f4d9ca35d1daa48a722d547f))
* match sdk-ts gas buffer, deposit ACL, and share price ([d1bc9c0](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/d1bc9c0b64358f250e0e661b0f8ecac918ab7e57))
* pin share price to one block and honor web3 gas-price strategies ([c5d3f29](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c5d3f2987fef4c8d5b2c665b7ebf368dc3eaa57c))
* price writes with ethers-style EIP-1559 fees instead of legacy gasPrice ([b35f735](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b35f735b737a255b7a55552869d2903d0827b477))

## [2.4.1](https://github.com/OrionFinanceAI/orion-finance-sdk-py/compare/v2.4.0...v2.4.1) (2026-12-24)


### Documentation

* mainnet notebooks ([ed92ae1](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/ed92ae1754731243907c89eba16405c3e0f81fcb))

## [2.4.0](https://github.com/OrionFinanceAI/orion-finance-sdk-py/compare/v2.3.2...v2.4.0) (2026-12-23)


### Features

* add admin twin asset address map and bump to 1.5.0 ([7e53583](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7e5358357e6514ca12f6e7e61697a41d52419004))
* add IntentSession for modular skfolio fit → submit ([26e9552](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/26e955263f6d0e024622539fa32bbc705d55f8ea))
* add mainnet chain registry ([593e64f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/593e64f5d07e9e7ffb63ae01bd7926b1ae8595e9))
* add mainnet chain registry placeholder ([f4efc5b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f4efc5b000568d05a5bb97fb16b7adc3f17e44fb))
* add more tests for contracts.py ([c4c26f8](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c4c26f822d1c41f437ba16d84f50c1a32b3bb0ef))
* add one-line installer script ([6c49643](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/6c49643c180b81fb906b9ac96caa5798c22a31f8))
* add Orion HPKE, add encrypted vault + role APIs, closes [#90](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/90) ([27e1abf](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/27e1abffe1f580732a2b1945d25b62fa9bef3421))
* add PriceAdapterRegistry.price_history for whitelisted asset screens ([ceb2de5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/ceb2de50aa6deefd9ca175cf48d2a8ecca9231b1))
* add sell-side execution cost via eth_call state overrides ([c819a46](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c819a463ec91a9f2edf820a256002048d93db6b4))
* add transparent intent history and benchmark-relative stats ([5ca84e3](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/5ca84e3c63dfb1de126e2245707aa2e1657ea0e4))
* add vault metadata and get_intent reads for manager/LP analytics ([e58967b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/e58967b213e6b9ff931cc373b012ba0ba00b9a92))
* added hardcoded vaules to types ([fd43cd3](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/fd43cd3962ce827b4dd320b170b2cff59e9e922b))
* ape testing config ([e711c41](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/e711c41a10273a433b53ad110a03091d9fb8af4b))
* bundle js package into pypi release ([b6c5215](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b6c5215b41dc25dff1925e182bc20f97bc6085e1))
* can_request_deposit ([6003c84](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/6003c84527ff78f2d1ba2ca18a05443a05e5a608))
* **cli:** add --chain / CHAIN selection for sepolia and mainnet ([8d9dade](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/8d9dadec9e83069e9e210a05c062a38efa9dc63d))
* **cli:** prompt and lock console network for the session ([b01c55a](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b01c55a83ddaf9670794e26e172ab5aee3951de9))
* Contracts Update ([271c43e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/271c43e8f896ca3f138e864529d740d2398d6119))
* convert CLI deposit amounts from human units using on-chain decimals ([bde2d0f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/bde2d0fa4b47637141d492059f4de0c65d636637))
* coverage sepolia tests ([f8b6130](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f8b6130dd85878fb52e304081f4483e5eba8486a))
* default RPCs and inut for priv keys when installing ([f9b4c60](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f9b4c60d09141c5abafa833e7d1665a246e23d3e))
* deploy transparent vault, closes [#9](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/9) ([84a0ee6](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/84a0ee645e7d6bec721d7c0b6220dace4218cb35))
* deploy_orion_vault, return decoded logs ([442f341](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/442f3410a17a735783946be992d7db4b4a53f5cc))
* deploy_orion_vault, return decoded logs ([055e52d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/055e52d63dd0658e624fde1db532086eac178a6b))
* encrypted intent subcommand ([7894333](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7894333e6c43e18ef03d7cc2fbf33be6df987f2a))
* encrypted vaults support ([0ec7975](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/0ec7975c56f179a9ef93405cb437efded712c272))
* enrich non-idle submit UX with phase context and opt-in wait ([547c216](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/547c21690c74dba0755f90fb21666c20b85b0f54))
* estimate buy-side execution cost via previewBuy vs oracle ([73e4b70](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/73e4b705b1fc5dc9a8e7d4d9cddfe8b050a5340a))
* estimate Uniswap v3 execution cost via get_cost ([9f1b9cf](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9f1b9cfc5fba8b2defdb459a55e3b964062f0a99))
* explicit env variables management ([aefed65](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/aefed6552b61d5109d108f5db3d13e61da0f17b3))
* expose contract helpers at package root for notebook usage ([cbfe696](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/cbfe696de91035fc663306b4938bf47659a3ac52))
* fall back to public Ethereum RPCs for execution cost estimates ([04b2841](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/04b28410f418a48c0f31a03b3537484c3bc8cc30))
* general purpose intent API, closes [#7](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/7) ([cf619d1](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/cf619d1c2bee03d792f49fdb4c8e8e84e189861f))
* general purpose intent API, closes [#7](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/7) ([72832bf](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/72832bfc65230e982212001603bebe96715c435d))
* get_investment_universe ([d92d255](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/d92d255591287be091d645d9704c5d489737263a))
* group the interactive menu and unify transaction, error, and confirm panels ([bdcc6b0](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/bdcc6b0591cf45a98df8996e2685cc55fe850656))
* host sh install script ([68de6f5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/68de6f502815a83e3d257281d32be5a8b9b7234d))
* host sh install script ([8d33f10](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/8d33f10bccebd485bbe267ad79384fa96dde96cb))
* intent submission API integration ([0d2be2f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/0d2be2f66e2c4fdca336bb466433b58935b16647))
* interactive CLI and tests ([9f209ff](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9f209ff2435b043ce9c49fe3ac38936df9054479))
* manager_intent_decimals ([68f787e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/68f787e533270c44efadc56a9376e2845a629afc))
* more config, LO functional sepolia forking tests ([fb8408e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/fb8408ec629f67f27bac5e9380a0c58f5f16062a))
* move Abis into setup/toml for pypi distribution support. ([3971ae5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/3971ae5ac19d94df40c14108fbb70d5dbf40861f))
* OrionConfig sepolia functional fork test ([bfbdc76](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/bfbdc76d749cb255455692b38b7e97633fd10ad7))
* pin abis-v2.7.10, add share-claim methods, and add skip transparent submitIntent when onchain intent is unchanged ([99384fe](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/99384fe61f9fa5910f2176d448b23b4596483822))
* pin abis-v2.7.10, add share-claim methods, and bump to 2.2.5 ([9e8367c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9e8367c481f7052ded82777a99edc5e84f7d10fb))
* pin abis-v2.7.2 and send holder/transfer ACL on createVault ([a866acb](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/a866acbe03b9d38e584df9d32641e8d5489c2148))
* pin abis-v2.7.2 and send holder/transfer ACL on createVault ([f03aea5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f03aea57f0788803d331decf32521d0bf5953da3))
* PIT prices via PriceAdapterRegistry and portfolio %TVL, closes [#71](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/71) ([634034f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/634034f61ac27786130ae69af69aa0f8b3eae750))
* plaintext intent submission, closes [#6](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/6) ([4c86b41](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/4c86b4161caa6cfc4c24f889f556fefb057a9d8f))
* polish CLI with Rich console UI and rename submit-order to subm… ([abb799d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/abb799db4295792dc1d236531f6fc65e5226dded))
* polish CLI with Rich console UI and rename submit-order to submit-intent ([86dc383](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/86dc383a1295be0d9366d09b208b0b9ebba4e4d0))
* privacy ([5abc85b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/5abc85b44cb9c126bc48028da5be43afccadbbf8))
* protocol-parity checks for factory ([84ca04a](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/84ca04a19fe59eacd82b90ebb4064e18e733003f))
* pypi release, closes [#8](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/8) ([b780585](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b780585c62e644a41b48a52525a20af17df96a3b))
* python&gt;js&gt;zama&gt;js&gt;python&gt;ethereum ([ef544f6](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/ef544f6c1f22e6f54ce0ee868875ff45ffb9b2cb))
* separate contracts / python sdk repos ([c4847e7](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c4847e748c479d29df352904a11179efdfa022e1))
* sepolia fork tests for  Intent Decimals, Whitelist checks, fee, cooldown, vault checks, etc ([f985510](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f9855104a9efe9ea5fb1b3dfc833a99319c2db0c))
* set mainnet OrionConfig address in chain registry ([acda94f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/acda94fb4d7ead183fbcfe0c7f25fe00d9caa9cc))
* subprocess payload setup ([15a58f8](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/15a58f8c3b0ca924db8d1186487fca667efb40f1))
* support historical PIT vault valuation and resilient price history ([cbab283](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/cbab28306eba3ee5954c774a4fdd133fc5f941f0))
* uniswap cost estimation ([9c63b81](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9c63b81a05df4a1f3e3d09030be0a6b16db2e84f))
* update-curator ([90b51c8](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/90b51c8b66f5a9821274847fe5c5f4b4f3fcdb1a))
* updateFeeModel ([568835f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/568835f43a55a82b8052519843dcfe6689d3fc38))
* use object to represent contracts ([0e25fd1](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/0e25fd172885d579418b078481b4ac39a2639b81))
* vault share price history, at-block reads, and public RPC fallback, closes [#5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/5) ([ad43aa5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/ad43aa594a44463942d4e68b4b039580966004c0))
* vault_pending_ops ([bc33d8d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/bc33d8db5aef7a6687f05647b49fa4ce5c8c0eda))
* volume fee to netting fee ([cd47fdb](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/cd47fdbdb89aa4db1f8e23054a82a945ac9e61f1))
* whitelisted asset names are fetched onchain ([9e56837](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9e568375b864df2194cf154e434a7c01090e231d))
* whitelisted assets in console/cli ([2bf51c5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/2bf51c54fbf45ffcdd015cadcc4218faa1019a92))


### Bug Fixes

* add decimals to pending vault fees ([787f143](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/787f14340a40a2ac88d3b2cdcba2326a41cfd87a))
* address syncing for validation ([c22be23](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c22be23eab2726335a4454b8c59fe32f54373052))
* align cost timestamps, sell underfill errors, and ERC-20 symbol() typing ([7db6f0d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7db6f0d35139e09664499f95011d120bbba7ef69))
* annotate _acl_allows *call_args ([76fece5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/76fece5e4474d14c5825274832229bc112e8bf0f))
* append the export PATH=... line to ~/.bashrc ([cb2002b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/cb2002bd97a1aebeff114d8a0cca86da829373bd))
* avoid echocing the secret key ([18444d6](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/18444d6cc8ecb19c8de7c5e5d23de4bc0a97e68b))
* bump ABIs ([5657d0e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/5657d0e7dc5ad850cf692c106fa9b5263b99110d))
* call vault ACL views with from=vault as msg.sender ([1c67a15](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/1c67a15446071c80fc2444992f6db693842b06e4))
* chain ID handling logic ([b132017](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b1320176a04963dd5a345ed509734706c19ddca6))
* ci ([489867e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/489867efc50bf55786f2e67a2fa37b2db435aaef))
* CI ([a785b2c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/a785b2c44f98ac9c1594c4a2eed810b4d1558672))
* ci env ([1a40616](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/1a40616fcd9a9ea4288b843fc9c045891c3c2bff))
* ci env ([596e45e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/596e45e2918c388edf9f980a3468b6594c19bccc))
* CI fork ([7e52d4e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7e52d4e9d0986f1442dbefd65ab45671d4cc02fc))
* CI to not skip fork tests ([573afc5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/573afc567ddc255ab3b24979c3901d1959443ef7))
* **ci:** publish only successful push builds of main at the tested commit ([627c445](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/627c445cd61ad4355bfd498289d7a8296f145e03))
* **ci:** validate tagged commit and recover partial PyPI uploads ([f6e5f30](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f6e5f30d9db8eeddc7ffa190215b7f9722620d4f))
* CLI bugs ([034f980](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/034f98036e6abd695a72a4ec6ce1c78650a0d7c6))
* codestyle ([ad0791c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/ad0791c42c87724407da5519dcf24ddcdf468b59))
* codestyle ([1c432e9](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/1c432e9359071f4b6bd7711de14bbe83c24003e7))
* conflicting node versions ([152c067](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/152c0676d96a38178f73bef838c689f884687e01))
* contracts api ([c2101b9](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c2101b9e8fe1a0fc77867d64a77577cfc0623dc8))
* contracts API ([96de301](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/96de3017a9d7425b0170db7817abbfc70a8b6095))
* contraint sdk version in docs ([b6283d2](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b6283d2eaa832eb27319b5737f91f0d36db02c6b))
* **costs:** reject future dates, non-finite sizes, and mismatched historical pool snapshots ([96ae4b8](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/96ae4b8ede4778a7fd4a472c37ff3267b9d3b5ef))
* **costs:** reject preloaded snapshots that do not match the registry pool ([c30c1b9](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c30c1b925860b9b606f2029a01833e1047953047))
* cut share-price sampling RPC load and add stats analytics ([d9d3253](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/d9d325393f0c2000eaae1b15fc463ec03f331f90))
* default vault set to transparent ([b84035c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b84035c38605253bc29ea38a4e203bd3d5c7948d))
* deployment config ([39f9675](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/39f967584abfd7d3c6b04a0cf4cefa1cd5cba93c))
* **deps:** move uv overrides to pyproject and pin soupsieve in docs extra ([c48cc71](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c48cc7116c9359c0dc0007e3c1cfb9fbd3d4da65))
* **deps:** pin soupsieve&gt;=4 for CVE-2026-12619x ([de1ce9d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/de1ce9df3566e9cae874b8d2264a1637ff487067))
* **deps:** pin soupsieve&gt;=4 for CVE-2026-12619x ([4da665f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/4da665fa1382bf72e8d361d5b2feff601d8d7f58))
* **deps:** update uv.lock ([eb1fc0e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/eb1fc0e454bf38eb6f031fb3ccfc6eb0c85069de))
* dev abis ([0a842fc](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/0a842fcf1142745756405c6d95e4db630c275e97))
* docs link ([0ea670f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/0ea670f0e0c98232cf2ba9fc581fd8174bd9e533))
* docs workflow ([c06282c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c06282c2937575b0ff0fb62ed9d412a478742a9a))
* encrypted vault test: ([cf46f07](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/cf46f0727c9717a0dfe381a215171f48413178e9))
* env ([2f0b0b5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/2f0b0b56838cf32fbbc6b39a40e65af8380a882e))
* env file example ([caf21c3](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/caf21c39a1638df6989fa2814b0ddb26c9886bf6))
* **erc20:** retry symbol() with bytes32 when string ABI decoding fails ([4e24fe8](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/4e24fe8a5466f7ed6ad053d08e1abc05d3fb0128))
* factory api ([a62804a](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/a62804a236999ab9c300a00c5e195d0c022234b5))
* fee checks after input ([38fe587](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/38fe5875b6e11563fd04ed732252c3e5a8979e34))
* floor negative lag-1 autocorrelation in the SASR track record ([1e89950](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/1e8995041451f08449e981d3559851cc56bfbc46))
* fork test config ([7a7429b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7a7429b92653dc7650bb15773eaffed46ccf509f))
* formatting ([8d5b36c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/8d5b36c2e49a2de53967cf0c772524ec0fe04c65))
* getAllWhitelistedAssetNames ([de13f0d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/de13f0ddc14d321efbc331c691261b294f6f183a))
* graceully fail offchain for vault name and symbol ([43f1c9b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/43f1c9b801163f29a726d89d30aace27538d3d23))
* handle gracefully missing npm sdk ([5d439e1](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/5d439e1ab8e5aba341cc8dee287ad913612a3953))
* handle gracefully missing npm sdk ([64592fc](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/64592fc74982266297c249bf17249543ef37a78f))
* harden get_cost shares typing and pin adapter lookup to block ([6a7ac4a](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/6a7ac4aefc65acf8474083060beb2fdc0b1fa754))
* harden stats/RPC edge cases and raise unit coverage ([a1cac59](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/a1cac59fd16ce299d680fd688cf3febd3f205044))
* harden workflows and ACL tx/error handling ([b2a9ab5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b2a9ab5d5ace7e7c4d3392d3545055c94978cdb0))
* HTML tittle ([d8e5f82](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/d8e5f8237e6fd7bb180c98f2042f23404c9ef61e))
* include abis in pypi distribution ([478aca5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/478aca59dfaf1170fffb68749becd1dd67a7725c))
* **install:** create .env exclusively and skip existing paths or symlinks ([64df8ae](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/64df8aee719dcbcb902f3853d5e964bc54f1f8b9))
* **install:** create .env owner-only before writing keys ([977fcdd](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/977fcdd5f00f22c8f738308b0944c69bcf6c13c2))
* int requirement for smart contracts ([f15e494](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f15e494b012b1937ee963c0e30f3a6b87c75b480))
* LLM docs to include verbose docs about the API ([e880125](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/e8801250a2adef103803496ae9ca02d16d562f6b))
* load .env before chain and RPC selection in write Web3 connect ([5872c27](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/5872c27961c745aad5e3d034ba1228c2717ee232))
* logs, try catch logic ([ea17507](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/ea175072fc237e201ce709812b4d948f2a7e1736))
* management fee bug ([25a2ad6](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/25a2ad63102bd739f9a2de6686f9a13ee0839270)), refs [#21](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/21)
* minor ([254ae54](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/254ae54f7275ca0d34134a86f29f2765bccb8ed3))
* minor params ([85d653c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/85d653c1f12632e210d5ca535649e4096795292c))
* networks.active_provider ([86247d5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/86247d50dde216f0434d710cf8ea0065417cec3f))
* no banner using cli ([e077d1f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/e077d1fca83868e68373c3f42692fce3ee20c4ca))
* non zero gas limit ([9d87806](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9d87806d441c94b8592fece9137a856d2a4889eb))
* normalize addresses to EIP-55 and expose holder/transfer ACL in console ([27e999e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/27e999e9e7f4461c07b3c58129904da08e491b7b))
* one single node for fork tests ([ac4f420](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/ac4f420c2e19ea7e1621467146872c481bc51427))
* package issues ([2cf50c1](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/2cf50c158914acb7497b3dfafbbaf95a0fc52ab1))
* pager behavior optional ([bdd802d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/bdd802d229dbb10e89f7d2c20f117b2247ca1c78))
* pandas 3 ts ([9f7ed43](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9f7ed43e2b50c3840ad2f8a8f655a855f2a513dc))
* performance and management fees; user sets percentage -&gt; transform to basis points before vault deployment ([7c65e83](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7c65e832ba114ad9b537ecaececa872f927651a8))
* PR review ([13abd9d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/13abd9da3a9e3a54b64d5e9ee90f4fb6e815aa9a))
* quickstart import ([aa09e02](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/aa09e02a2aeb14abded109c35afbf57a45f00a8a))
* raise SystemNotIdleError ([f41cc28](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f41cc28f5e140b5f72f5af7f043910c6c20b8e39))
* raise TransactionFailedError and resolve ACL getters by name ([72663e0](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/72663e0bd130c8f9348303837933940cf4f3b9d3))
* readme ([71bf9c5](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/71bf9c5fde4fa6f232361580f4b7de14e8cd4bdf))
* README.md ([ffdccd6](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/ffdccd620c5d9ac9fab8db6e40801afa004a3914))
* regenerate CNAME in ci ([13af5dc](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/13af5dccbfb576e82224be6e12b1b91257c23dac))
* remove fuzzer ([bf7b8a9](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/bf7b8a96fbb5e3f92c200bd94dcd4ff52537fbf9))
* require chain-specific OrionConfig env ([47b89b3](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/47b89b31f7a1b6eb970fc12180cca6c828034ae0))
* resolve OrionConfig address from RPC chain ID, closes [#110](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/110) ([553722c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/553722c535183cd12713797c3eb83b40e61ad298))
* resolve OrionConfig address from RPC chain ID, closes [#110](https://github.com/OrionFinanceAI/orion-finance-sdk-py/issues/110) ([4a6a579](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/4a6a5795b7a76fc6df5a28152a4b5eebbdaf5ecd))
* restore entry_point and update fee_type help ([d974451](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/d9744516dde1a46794a17ce8c502a4846508d782))
* scale PIT TVL by token and underlying decimals ([fefe746](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/fefe7462a51439af94a3ede2d54b3426f971164b))
* scale PIT TVL by token and underlying decimals ([f5851ee](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f5851eec9cc39c5d95016fc98d6f91ecec4824cc))
* sdk docs logo link ([afb498b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/afb498bc5e391d587cf4b364aba8083312c73015))
* Sdk shall be agnostic of the portfolio management pipeline ([9d961c6](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9d961c62dd2ac3f115c7d8735acd679fd157159c))
* **security:** .env owner only; verified builds; verified contracts ([75cc045](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/75cc045c6d8281aaf2c52aaafa7b9a0fe11ad42a))
* **security:** bump certifi, pin ruff, and refresh uv lock/tooling ([1a20c6f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/1a20c6fbe4fa6d72e46a0124d7c7ac532a637785))
* **security:** bump certifi, pin ruff, and refresh uv lock/tooling ([5d2b875](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/5d2b8759a68a9d24c11f928bd1b1bee216cf661d))
* **setup:** verify SHA-256 of downloaded contract ABIs ([9276a0f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9276a0f796e41a274e6015849e69582ec799a523))
* skip transparent submitIntent when onchain intent is unchanged ([2641a86](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/2641a8679930d182439aec3d355d99dcbc692f20))
* **stats:** ignore terminal stub when checking daily cadence ([2c9e354](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/2c9e354bcb1d85a52376584fb93b9d434bb8b14d))
* **stats:** judge daily cadence from each column's observations ([8111859](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/811185960159c52bf4a7db98b71d78e96dea6e0b))
* **stats:** mask sub-daily stub returns in daily panels ([15d2bd2](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/15d2bd2cab9f01ff6f92c8c2a4d30cd1e0150e24))
* **stats:** mask sub-daily stub returns in daily panels ([224fe68](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/224fe68242abb57752605af065ba0ccec1b911a9))
* **stats:** reject intraday panels hidden by a long gap ([0a9213e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/0a9213e93c0b27d98c528ddf01df0b4371322ba8))
* **stats:** report daily-interval majority in cadence errors ([371e32d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/371e32d8d2dc327e8eb82e8d7c1e673390540d86))
* **stats:** treat non-finite prices as missing observations ([6b75f15](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/6b75f1552292a8844376309b4ada3dc421b654df))
* **stats:** use price observations and positional rows for gap masking ([8e2154e](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/8e2154e8ddc6c8794b0e64af0452d2412a9ef607))
* stop interactive CLI tests from hanging on exhausted prompts ([9167c54](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9167c548c030b159939ad8a73797dc022bbcd39d))
* test params ([71c3603](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/71c36037d89fcb1619760b5f1fefb923f06e2c84))
* tests ([10cc5aa](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/10cc5aabf689b4a4ae1082332ebf1677813e8bea))
* tighten intent_history bounds and ERC-20 override probing ([6923b44](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/6923b443ef7b01a49c62a20f181347afa122b7eb))
* typing ([22b6144](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/22b6144f780fb821f5f1e3e3d85458ad756b5520))
* **uniswap_v3:** include current tick, fail sell underfills, and convert size via to_base_units ([838ebc4](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/838ebc420fd3a876b55f16d467f624836a97e427))
* Update README.md ([2d5b875](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/2d5b87548b58ef20679c2bddc547c054f3e102e8))
* use chain-scoped SEPOLIA_RPC_URL / MAINNET_RPC_URL; drop bare RPC_URL ([4b9445f](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/4b9445f4310bd7153a32d76769b9196a588fd712))
* uv lock ([4164a6c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/4164a6cc03313e5fc1a0e613ef4a3f392d80d564))
* VAULT_DEPLOYER_PRIVATE_KEY` to `MANAGER_PR  IVATE_KEY ([70f0cc2](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/70f0cc2233e11655816ab0c4b1fdf969c413f90d))
* weight in intent ([f4fd2a1](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f4fd2a1d695d40e8b199bd4ba0a27d689f187403))


### Reverts

* encrypted vault changes ([1136f52](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/1136f5228cb5ccba28d6ac028409279f92897748))


### Documentation

* add custom theme files ([4592b23](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/4592b23cc5fdf492893fb2f0b4a7c0089924bd49))
* add investment universe research notebook with excess returns and skfolio ([f9bf238](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/f9bf23871757ae596209df7e15ae2fcd347765f0))
* add security notes to README ([c18206b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c18206b16e2241670ed898dcc0bdbfae98344a72))
* badge path ([b5f0b32](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/b5f0b32fdcc224e9b891ed38be83684f49a15d04))
* clarify .env gitignore guidance for user repositories ([014d5cb](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/014d5cb34ded26c83d839e7e9bd676b5f476a519))
* clarify fee-model update cooldown in CLI and SDK ([4dbd0f2](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/4dbd0f2c6636ca3bd9a4d25225770a50c12b8d24))
* css ([3ed608a](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/3ed608aac10be34ff66d81d03995313903ab869b))
* document console, universe, and Sepolia twin mapping ([1a9e92a](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/1a9e92aaf94459b297c5a0e072a15de78287880a))
* documentation infrastructure ([0a81408](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/0a814081892c552c444d7f1428b347dfd05941cd))
* index ([7f914ed](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/7f914ede9299c6cfc177217fb7fa1855d9d0ec6d))
* index sdk ([c39ab05](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/c39ab05fecb978938154df0b36cef43d9ff1101f))
* landing documentation page ([e0c9b7d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/e0c9b7dd360819bfcd64ef326e035b46232df187))
* manager docs centralization ([bf7bcd9](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/bf7bcd94563ee13f6b6ce751213e63dc885a9adb))
* note MAINNET_RPC_URL is required when constructing ExecutionCostEstimator without rpc_url ([932fa6a](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/932fa6ab385b0c3b271dbd57cca3e0ad7f08fd11))
* notebook logs ([3fd28d2](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/3fd28d2ffae114d34077b93273aa2474539780a8))
* notebook quickstarter ([062af17](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/062af17c3dfb701971d9ec3da9287f12427951f2))
* notebook quickstarter ([9fd0a2c](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/9fd0a2c79b49966b1157f4ffeafd97a2dddd556c))
* readme ([59d842d](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/59d842d4c0e6753b1e3e3f5ae184a5515c6b3af2))
* Sepolia-compabile intent ([40d8532](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/40d8532784953a232af49bbf75b7aa68783ed9a6))
* slim README and restyle sdk.orionfinance.ai landing for Orion brand ([33961e4](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/33961e42c2c1393e3fbf1e7cf0fc42cbde4f14f2))
* update README repo to match new installation from pip. Link to docs from README. ([0b88d38](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/0b88d3871f7b4a5d1218b75de83a615fbf6267cc))
* verbose error log ([a20f86b](https://github.com/OrionFinanceAI/orion-finance-sdk-py/commit/a20f86b80e539d281f77716d39efd892c4c96271))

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
