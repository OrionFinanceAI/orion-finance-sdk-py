<div align="center">

<img src="https://docs.orionfinance.ai/img/Orion_Logo_blue_horizontal.svg" alt="Orion" width="75%">

[![codecov][codecov-badge]][codecov] [![Sourcery][sourcery-badge]][sourcery] [![Github Actions][gha-badge]][gha]

[![LinkedIn][linkedin-badge]][linkedin] [![X][x-badge]][x] [![Telegram][telegram-badge]][telegram] [![Discord][discord-badge]][discord]

</div>

[gha]: https://github.com/OrionFinanceAI/orion-finance-sdk-py/actions
[gha-badge]: https://github.com/OrionFinanceAI/orion-finance-sdk-py/actions/workflows/build.yml/badge.svg

[codecov]: https://codecov.io/gh/OrionFinanceAI/orion-finance-sdk-py/graph/badge.svg?token=SJLL2VVQDS
[codecov-badge]: https://codecov.io/gh/OrionFinanceAI/orion-finance-sdk-py/branch/main/graph/badge.svg

[sourcery]: https://sourcery.ai
[sourcery-badge]: https://img.shields.io/badge/Sourcery-enabled-brightgreen

[linkedin]: https://www.linkedin.com/company/orionfinance/
[linkedin-badge]: https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white

[x]: https://x.com/OrionFinanceAI
[x-badge]: https://img.shields.io/badge/X-000000?style=for-the-badge&logo=x&logoColor=white

[telegram]: https://t.me/orionfinance_ai
[telegram-badge]: https://img.shields.io/badge/Telegram-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white

[discord]: https://discord.gg/8bAXxPSPdw
[discord-badge]: https://img.shields.io/badge/Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white

[docs]: https://sdk.orionfinance.ai/
[docs-badge]: https://img.shields.io/badge/Documentation-Read%20the%20Docs-blue?style=for-the-badge&logo=readthedocs&logoColor=white

## About

A Python Software Development Kit (SDK) to facilitate interactions with the Orion Finance protocol. This repository provides tools and utilities for quants and developers to seamlessly integrate with Orion's [onchain portfolio management infrastructure](https://github.com/OrionFinanceAI/protocol).

Full install, CLI, and Python guides live in the [documentation](https://sdk.orionfinance.ai/).

<div align="center">

[![Documentation][docs-badge]][docs]

</div>

## Security

- **Keys stay local.** Transactions are signed in your process, and only the signed transaction is sent to your RPC endpoint. Private keys are read from environment variables or `.env`.
- **Protect `.env`.** It holds private keys. `install.sh` creates it in the current directory, readable only by you, and will not write over an existing path. This repository's `.gitignore` excludes `.env`, but your own repository may not: add `.env` to its `.gitignore` before staging files. Do not share it.
- **Choose your RPC.** `install.sh` probes several public Sepolia RPC endpoints and writes the first one that responds to `.env`. Set `SEPOLIA_RPC_URL` yourself to use a provider you trust.
- **Contract ABIs are verified.** The build downloads them from a pinned `protocol` release and rejects any file whose SHA-256 does not match.
- **No network service.** The SDK and CLI run in your environment and do not open a listening port.

## License

This software is distributed under the BSD-3-Clause license. See the [`LICENSE`](./LICENSE) file for the full text.
