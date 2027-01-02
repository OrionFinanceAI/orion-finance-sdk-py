"""Interactions with the Orion Finance protocol contracts."""

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from importlib import resources
from typing import Any, Iterable, cast

from dotenv import load_dotenv
from web3 import Web3
from web3.exceptions import BadFunctionCallOutput, ContractLogicError
from web3.types import HexStr, TxReceipt

from .console_ui import print_warn, progress_step
from .orion_config_env import (
    MAINNET_CHAIN_ID,
    has_explicit_chain_selection,
    resolve_active_chain_id,
    resolve_ambiguous_write_rpc_url,
    resolve_configured_write_rpc_url,
    resolve_orion_config_address,
    write_rpc_env_name,
)
from .rpc import (
    block_at_timestamp as lookup_block_at_timestamp,
)
from .rpc import (
    build_tx,
    call_with_rpc_retry,
    gas_limit_with_buffer,
    get_block,
    make_http_provider,
    pick_default_mainnet_rpc,
    pick_default_rpc,
    tx_fee_params,
)
from .types import ZERO_ADDRESS, VaultType
from .utils import (
    MAX_MANAGEMENT_FEE,
    MAX_PERFORMANCE_FEE,
    checksum_address,
    validate_var,
)

load_dotenv()

# Gas limit for eth_call (view) when ORION_FORCE_VIEW_GAS is set (dev forks).
_VIEW_CALL_GAS = 15_000_000
_VIEW_CALL_TX = {"gas": _VIEW_CALL_GAS}

_TIMESTAMP_THRESHOLD = 1_000_000_000
_SECONDS_PER_DAY = 86_400
_DEFAULT_BLOCK_TIME_SECONDS = 12.0
# Matches sdk-ts OrionVault.sharePrice().
_SHARE_PRICE_SCALE = 10**18


def _share_price_from_totals(total_assets: int, total_supply: int) -> int:
    """Return ``(totalAssets * 10**18) / totalSupply``, or ``0`` when supply is 0."""
    if total_supply == 0:
        return 0
    return (int(total_assets) * _SHARE_PRICE_SCALE) // int(total_supply)


def _get_view_call_tx():
    """Return tx dict for view calls: gas override only when ORION_FORCE_VIEW_GAS is set (e.g. fork tests)."""
    if os.getenv("ORION_FORCE_VIEW_GAS"):
        return _VIEW_CALL_TX
    return {}


def _call_view(
    contract_fn,
    block_identifier: int | str | None = None,
    *,
    tx: dict | None = None,
):
    """Execute a view/pure contract call (uses gas override in fork/dev when ORION_FORCE_VIEW_GAS is set).

    Args:
        contract_fn: Bound contract function call (e.g. ``contract.functions.foo()``).
        block_identifier: Optional block number or tag (default: ``"latest"``).
        tx: Optional ``eth_call`` transaction fields merged over the default view tx
            (e.g. ``{"from": vault}`` so ACL contracts see the vault as ``msg.sender``).
    """
    call_tx = {**_get_view_call_tx(), **(tx or {})}

    def _do_call():
        if block_identifier is None:
            return contract_fn.call(call_tx)
        return contract_fn.call(call_tx, block_identifier=block_identifier)

    return call_with_rpc_retry(_do_call)


@dataclass
class TransactionResult:
    """Result of a transaction including receipt and extracted logs."""

    tx_hash: str
    receipt: TxReceipt
    decoded_logs: list[dict] | None = None


class SystemNotIdleError(RuntimeError):
    """Raised when the protocol is not idle for the requested operation.

    Attributes:
        operation: Short verb phrase (e.g. ``"submit order intent"``).
        status: Protocol snapshot from ``protocol_status()`` when available.
        hint: Optional extra guidance for operators.
    """

    def __init__(
        self,
        message: str,
        *,
        operation: str | None = None,
        status: dict | None = None,
        hint: str | None = None,
    ):
        """Attach operation context and optional protocol status to the error."""
        super().__init__(message)
        self.operation = operation
        self.status = status or {}
        self.hint = hint


def require_system_idle(operation: str) -> None:
    """Raise ``SystemNotIdleError`` with phase/epoch context if not Idle.

    Logs a one-line warning and advances ``progress_step`` when inside
    ``operation_progress``, so CLI submit flows stay transparent.
    """
    progress_step("Verifying protocol is idle")
    if OrionConfig().is_system_idle():
        return

    # Lazy import avoids circular dependency with ``protocol``.
    from .protocol import format_not_idle_message, protocol_status

    try:
        status = protocol_status()
        message = format_not_idle_message(operation, status)
        summary = (
            f"Protocol not idle: {status['phase_name']} (phase {status['phase']}), "
            f"epoch {status['epoch_counter']}"
        )
    except Exception:
        status = {}
        message = (
            f"Cannot {operation}: system is not idle. "
            "Writes are only allowed while Idle. Run: orion protocol-status"
        )
        summary = "Protocol not idle"

    progress_step(summary)
    print_warn(summary)
    raise SystemNotIdleError(message, operation=operation, status=status)


class TransactionFailedError(RuntimeError):
    """Raised when a mined transaction receipt has a non-success status."""


def load_contract_abi(contract_name: str) -> list[dict]:
    """Load the ABI for a given contract."""
    try:
        # Try to load from package data (when installed from PyPI)
        with (
            resources.files("orion_finance_sdk_py")
            .joinpath("abis", f"{contract_name}.json")
            .open() as f
        ):
            return json.load(f)["abi"]
    except (FileNotFoundError, AttributeError):
        # Fallback to local development path
        script_dir = os.path.dirname(os.path.abspath(__file__))
        abi_path = os.path.join(script_dir, "..", "abis", f"{contract_name}.json")
        with open(abi_path) as f:
            return json.load(f)["abi"]


def _connect_write_web3() -> Web3:
    """Connect to the configured write RPC and validate chain selection."""
    load_dotenv(os.getcwd() + "/.env")
    chain_id = resolve_active_chain_id()
    rpc_url: str | None
    if has_explicit_chain_selection():
        rpc_url = resolve_configured_write_rpc_url(chain_id)
    else:
        rpc_url = resolve_ambiguous_write_rpc_url()

    rpc_env_name = write_rpc_env_name(chain_id)
    if rpc_url:
        rpc_url = validate_var(
            rpc_url,
            error_message=(
                f"{rpc_env_name} environment variable is missing or invalid. "
                f"Please set {rpc_env_name} in your .env file or as an environment variable. "
            ),
        )
    else:
        default_rpc = (
            pick_default_mainnet_rpc()
            if chain_id == MAINNET_CHAIN_ID
            else pick_default_rpc()
        )
        if not default_rpc:
            raise ValueError(
                f"{rpc_env_name} environment variable is missing or invalid, and no default "
                f"public RPC responded. Please set {rpc_env_name} in your .env file or as an "
                "environment variable."
            )
        rpc_url = default_rpc

    w3 = Web3(make_http_provider(rpc_url))
    rpc_chain_id = w3.eth.chain_id

    if has_explicit_chain_selection():
        expected_chain_id = resolve_active_chain_id()
        if expected_chain_id != rpc_chain_id:
            raise ValueError(
                f"Configured chain ({expected_chain_id}) does not match RPC chain ID "
                f"({rpc_chain_id}). Fix CHAIN/CHAIN_ID or use the matching RPC URL."
            )

    return w3


class OrionSmartContract:
    """Base class for Orion smart contracts."""

    def __init__(
        self,
        contract_name: str,
        contract_address: str,
        *,
        w3: Web3 | None = None,
    ):
        """Initialize a smart contract."""
        self.w3 = w3 if w3 is not None else _connect_write_web3()
        self.chain_id = self.w3.eth.chain_id

        self.contract_name = contract_name
        self.contract_address = checksum_address(contract_address)
        self.contract = self.w3.eth.contract(
            address=self.contract_address,
            abi=load_contract_abi(self.contract_name),
        )

    def block_at_timestamp(
        self,
        timestamp: int,
        *,
        lo: int | None = None,
        hi: int | None = None,
    ) -> int:
        """Return the latest block number whose timestamp is <= ``timestamp``.

        Uses binary search over ``eth_getBlockByNumber``. Optional ``lo`` / ``hi``
        bound the search for sequential sampling. For long historical series prefer
        a dedicated ``SEPOLIA_RPC_URL`` / ``MAINNET_RPC_URL`` (public endpoints are
        rate-limited).
        """
        return lookup_block_at_timestamp(self.w3, timestamp, lo=lo, hi=hi)

    def _resolve_block(self, value: datetime | int) -> int:
        """Resolve a datetime, unix timestamp, or block number to a block number."""
        if isinstance(value, datetime):
            ts = (
                value
                if value.tzinfo is not None
                else value.replace(tzinfo=timezone.utc)
            )
            return self.block_at_timestamp(int(ts.timestamp()))
        if isinstance(value, int):
            if value >= _TIMESTAMP_THRESHOLD:
                return self.block_at_timestamp(value)
            return value

    def _daily_sample_points(
        self,
        start: datetime | int,
        end: datetime | int | None = None,
    ) -> list[tuple[int, int]]:
        """Sample ``(timestamp, block)`` pairs at daily cadence over a range.

        After the first day, each lookup searches only forward from the previous
        sample (with a small estimated window) instead of binary-searching the
        full chain. Ensures the end block is included when the last daily step
        did not land on it.
        """
        start_block = self._resolve_block(start)
        end_block = (
            call_with_rpc_retry(lambda: self.w3.eth.block_number)
            if end is None
            else self._resolve_block(end)
        )
        if end_block < start_block:
            raise ValueError(
                f"end block ({end_block}) is before start block ({start_block})"
            )

        start_ts = int(get_block(self.w3, start_block)["timestamp"])
        end_ts = int(get_block(self.w3, end_block)["timestamp"])

        if end_block > start_block and end_ts > start_ts:
            avg_block_time = (end_ts - start_ts) / (end_block - start_block)
        else:
            avg_block_time = _DEFAULT_BLOCK_TIME_SECONDS

        points: list[tuple[int, int]] = [(start_ts, start_block)]
        prev_block = start_block
        prev_ts = start_ts
        sample_ts = start_ts + _SECONDS_PER_DAY

        while sample_ts <= end_ts:
            day_span = max(int(_SECONDS_PER_DAY / avg_block_time), 1)
            estimated = prev_block + max(
                1, int(round((sample_ts - prev_ts) / avg_block_time))
            )
            estimated = min(max(estimated, prev_block), end_block)

            # Tight window around the estimate; expand until it covers sample_ts.
            half = max(day_span // 16, 64)
            while True:
                search_lo = max(prev_block, estimated - half)
                search_hi = min(end_block, estimated + half)
                if search_hi <= search_lo:
                    search_hi = min(end_block, search_lo + 1)

                lo_ts = int(get_block(self.w3, search_lo)["timestamp"])
                hi_ts = int(get_block(self.w3, search_hi)["timestamp"])
                if lo_ts <= sample_ts <= hi_ts or search_hi >= end_block:
                    # If lo overshot (estimate too high), fall back to prev_block.
                    if lo_ts > sample_ts:
                        search_lo = prev_block
                    break
                half *= 2

            block = self.block_at_timestamp(sample_ts, lo=search_lo, hi=search_hi)
            block = max(start_block, min(block, end_block))
            if block == prev_block:
                sample_ts += _SECONDS_PER_DAY
                continue
            block_data = get_block(self.w3, block)
            block_ts = int(block_data["timestamp"])
            points.append((block_ts, block))

            if block > prev_block and block_ts > prev_ts:
                avg_block_time = (block_ts - prev_ts) / (block - prev_block)

            prev_block = block
            prev_ts = block_ts
            sample_ts += _SECONDS_PER_DAY

        # Ensure the end of the range is represented when the last daily step
        # did not land on end_ts.
        if not points or points[-1][1] != end_block:
            points.append((end_ts, end_block))

        return points

    def _has_code_at(self, block: int) -> bool:
        """Return True if this address has contract code at ``block``."""
        address = checksum_address(self.contract_address)
        code = call_with_rpc_retry(
            lambda: self.w3.eth.get_code(address, block_identifier=block)
        )
        return bool(code)

    def _earliest_code_block(self, start_block: int, end_block: int) -> int | None:
        """Binary-search the first block in ``[start_block, end_block]`` with code.

        Returns ``None`` if the contract is missing at ``end_block``.
        """
        if start_block > end_block:
            return None
        if not self._has_code_at(end_block):
            return None
        if self._has_code_at(start_block):
            return start_block
        lo, hi = start_block, end_block
        while lo < hi:
            mid = (lo + hi) // 2
            if self._has_code_at(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo

    def _wait_for_transaction_receipt(
        self, tx_hash: str, timeout: int = 120
    ) -> TxReceipt:
        """Wait for a transaction to be processed and return the receipt."""
        return self.w3.eth.wait_for_transaction_receipt(
            cast(HexStr, tx_hash), timeout=timeout
        )

    def _decode_logs(self, receipt: TxReceipt) -> list[dict]:
        """Decode logs from a transaction receipt."""
        decoded_logs = []
        for log in receipt["logs"]:
            # Only process logs from this contract
            if log["address"].lower() != self.contract_address.lower():
                continue

            # Try to decode the log with each event in the contract
            for event in cast(Iterable[Any], self.contract.events):
                try:
                    decoded_log = event.process_log(log)
                    decoded_logs.append(
                        {
                            "event": decoded_log.event,
                            "args": dict(decoded_log.args),
                            "address": decoded_log.address,
                            "blockHash": decoded_log.blockHash.hex(),
                            "blockNumber": decoded_log.blockNumber,
                            "logIndex": decoded_log.logIndex,
                            "transactionHash": decoded_log.transactionHash.hex(),
                            "transactionIndex": decoded_log.transactionIndex,
                        }
                    )
                    break  # Successfully decoded, move to next log
                except Exception:
                    # This event doesn't match this log, try the next event
                    continue
        return decoded_logs


class OrionConfig(OrionSmartContract):
    """OrionConfig contract."""

    def __init__(self):
        """Initialize the OrionConfig contract."""
        w3 = _connect_write_web3()
        contract_address = resolve_orion_config_address(chain_id=w3.eth.chain_id)
        super().__init__(
            contract_name="OrionConfig",
            contract_address=contract_address,
            w3=w3,
        )

    @property
    def underlying_asset(self) -> str:
        """Fetch the underlying asset address."""
        return _call_view(self.contract.functions.underlyingAsset())

    @property
    def hpke_public_key(self) -> bytes:
        """Fetch the Orion HPKE recipient public key (X25519, 32 raw bytes)."""
        raw = _call_view(self.contract.functions.hpkePublicKey())
        if isinstance(raw, bytes):
            pk = raw
        elif isinstance(raw, str):
            hex_str = raw[2:] if raw.startswith(("0x", "0X")) else raw
            pk = bytes.fromhex(hex_str)
        elif isinstance(raw, int):
            pk = raw.to_bytes(32, "big")
        else:
            pk = bytes(raw)

        if len(pk) != 32:
            raise ValueError(f"hpkePublicKey must be 32 bytes, got {len(pk)}")
        if pk == b"\x00" * 32:
            raise ValueError("hpkePublicKey is unset (zero bytes32)")
        return pk

    @property
    def strategist_intent_decimals(self) -> int:
        """Fetch the strategist intent decimals from the OrionConfig contract."""
        return _call_view(self.contract.functions.strategistIntentDecimals())

    @property
    def manager_intent_decimals(self) -> int:
        """Alias for strategist_intent_decimals."""
        return self.strategist_intent_decimals

    def token_decimals(self, token_address: str) -> int:
        """Fetch the decimals of a token address."""
        return _call_view(
            self.contract.functions.tokenDecimals(checksum_address(token_address))
        )

    @property
    def all_token_decimals(self) -> list[int]:
        """Fetch decimals for all whitelisted assets (parallel to ``whitelisted_assets``)."""
        return list(_call_view(self.contract.functions.getAllTokenDecimals()))

    @property
    def whitelisted_assets_length(self) -> int:
        """Fetch the number of whitelisted assets."""
        return _call_view(self.contract.functions.whitelistedAssetsLength())

    @property
    def risk_free_rate(self) -> int:
        """Fetch the risk free rate from the OrionConfig contract."""
        return _call_view(self.contract.functions.riskFreeRate())

    @property
    def whitelisted_assets(self) -> list[str]:
        """Fetch all whitelisted asset addresses from the OrionConfig contract."""
        return _call_view(self.contract.functions.getAllWhitelistedAssets())

    @property
    def whitelisted_asset_names(self) -> list[str]:
        """Fetch all whitelisted asset names from the OrionConfig contract."""
        return _call_view(self.contract.functions.getAllWhitelistedAssetNames())

    @property
    def get_investment_universe(self) -> list[str]:
        """Alias for whitelisted_assets (Investment Universe)."""
        return self.whitelisted_assets

    def is_whitelisted(self, token_address: str) -> bool:
        """Check if a token address is whitelisted."""
        return _call_view(
            self.contract.functions.isWhitelisted(checksum_address(token_address))
        )

    def is_whitelisted_manager(self, manager_address: str) -> bool:
        """Check if a manager address is whitelisted."""
        return _call_view(
            self.contract.functions.isWhitelistedManager(
                checksum_address(manager_address)
            )
        )

    def is_orion_vault(self, vault_address: str) -> bool:
        """Check if an address is a registered Orion vault."""
        return _call_view(
            self.contract.functions.isOrionVault(checksum_address(vault_address))
        )

    def is_encrypted_vault(self, vault_address: str) -> bool:
        """Check if an address is a registered Orion encrypted vault."""
        return _call_view(
            self.contract.functions.isEncryptedVault(checksum_address(vault_address))
        )

    @property
    def orion_transparent_vaults(self) -> list[str]:
        """Fetch all Orion transparent vault addresses from the OrionConfig contract."""
        return _call_view(self.contract.functions.getAllOrionVaults(0))

    @property
    def orion_encrypted_vaults(self) -> list[str]:
        """Fetch all Orion encrypted vault addresses from the OrionConfig contract."""
        return _call_view(self.contract.functions.getAllOrionVaults(1))

    @property
    def min_deposit_amount(self) -> int:
        """Fetch the minimum deposit amount from the OrionConfig contract."""
        return _call_view(self.contract.functions.minDepositAmount())

    @property
    def min_redeem_amount(self) -> int:
        """Fetch the minimum redeem amount from the OrionConfig contract."""
        return _call_view(self.contract.functions.minRedeemAmount())

    @property
    def netting_fee_coefficient(self) -> int:
        """Fetch the netting fee coefficient from the OrionConfig contract."""
        return _call_view(self.contract.functions.nettingFeeCoefficient())

    @property
    def rs_fee_coefficient(self) -> int:
        """Fetch the revenue share fee coefficient from the OrionConfig contract."""
        return _call_view(self.contract.functions.rsFeeCoefficient())

    @property
    def fee_change_cooldown_duration(self) -> int:
        """Fetch the fee change cooldown duration in seconds."""
        return _call_view(self.contract.functions.feeChangeCooldownDuration())

    @property
    def max_fulfill_batch_size(self) -> int:
        """Fetch the maximum fulfill batch size."""
        return _call_view(self.contract.functions.maxFulfillBatchSize())

    def is_system_idle(self) -> bool:
        """Check if the system is in idle state, required for vault deployment."""
        return _call_view(self.contract.functions.isSystemIdle())

    @property
    def price_adapter_registry(self) -> str:
        """Fetch the PriceAdapterRegistry contract address."""
        return _call_view(self.contract.functions.priceAdapterRegistry())

    @property
    def price_adapter_decimals(self) -> int:
        """Fetch the price adapter decimals from OrionConfig."""
        return _call_view(self.contract.functions.priceAdapterDecimals())

    @property
    def liquidity_orchestrator(self) -> str:
        """Fetch the LiquidityOrchestrator contract address."""
        return _call_view(self.contract.functions.liquidityOrchestrator())

    @property
    def transparent_vault_factory(self) -> str:
        """Fetch the TransparentVaultFactory address."""
        return _call_view(self.contract.functions.transparentVaultFactory())

    @property
    def encrypted_vault_factory(self) -> str:
        """Fetch the EncryptedVaultFactory address."""
        return _call_view(self.contract.functions.encryptedVaultFactory())

    @property
    def orion_managers(self) -> list[str]:
        """Fetch all whitelisted Orion manager addresses."""
        return _call_view(self.contract.functions.getAllOrionManagers())

    def is_decommissioned_vault(self, vault_address: str) -> bool:
        """Check if a vault is fully decommissioned."""
        return _call_view(
            self.contract.functions.isDecommissionedVault(
                checksum_address(vault_address)
            )
        )

    def is_decommissioning_vault(self, vault_address: str) -> bool:
        """Check if a vault is currently decommissioning."""
        return _call_view(
            self.contract.functions.isDecommissioningVault(
                checksum_address(vault_address)
            )
        )

    @property
    def decommissioned_vaults(self) -> list[str]:
        """Fetch all decommissioned vault addresses."""
        return _call_view(self.contract.functions.getAllDecommissionedVaults())

    def remove_orion_vault(self, vault_address: str) -> TransactionResult:
        """Start vault decommissioning (manager or owner only).

        Signs with ``MANAGER_PRIVATE_KEY`` and verifies the signer is the vault
        manager.
        """
        require_system_idle("remove Orion vault")

        vault_address = checksum_address(vault_address)
        progress_step("Verifying vault registration")
        if not self.is_orion_vault(vault_address):
            raise ValueError(
                f"Address {vault_address} is not a registered Orion vault."
            )

        manager_private_key = validate_var(
            os.getenv("MANAGER_PRIVATE_KEY"),
            error_message=(
                "MANAGER_PRIVATE_KEY environment variable is missing or invalid. "
                "Please set MANAGER_PRIVATE_KEY in your .env file."
            ),
        )
        account = self.w3.eth.account.from_key(manager_private_key)

        # Resolve vault manager without constructing a full OrionVault (avoids
        # re-entrant OrionConfig init); use OrionVault ABI view call.
        vault_contract = self.w3.eth.contract(
            address=vault_address,
            abi=load_contract_abi("OrionVault"),
        )
        vault_manager = _call_view(vault_contract.functions.manager())
        progress_step("Verifying vault manager signer")
        if account.address != checksum_address(vault_manager):
            raise ValueError(
                f"Signer {account.address} is not the vault manager "
                f"{vault_manager}. Cannot remove vault."
            )

        nonce = self.w3.eth.get_transaction_count(account.address, "pending")
        remove_call = self.contract.functions.removeOrionVault(vault_address)
        gas_limit = gas_limit_with_buffer(
            remove_call.estimate_gas({"from": account.address, "nonce": nonce})
        )
        tx = build_tx(
            self.w3,
            remove_call,
            {
                "from": account.address,
                "nonce": nonce,
                "gas": gas_limit,
            },
        )
        signed = account.sign_transaction(tx)
        progress_step("Broadcasting removeOrionVault transaction")
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        progress_step("Waiting for confirmation")
        receipt = self._wait_for_transaction_receipt(tx_hash.hex())
        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )
        return TransactionResult(
            tx_hash=tx_hash.hex(),
            receipt=receipt,
            decoded_logs=self._decode_logs(receipt),
        )


class PriceAdapterRegistry(OrionSmartContract):
    """PriceAdapterRegistry contract for point-in-time asset prices."""

    def __init__(self, contract_address: str | None = None):
        """Initialize the PriceAdapterRegistry contract.

        Args:
            contract_address: Optional registry address. If omitted, resolved from
                ``OrionConfig.price_adapter_registry``.
        """
        if contract_address is None:
            config = OrionConfig()
            contract_address = config.price_adapter_registry
        super().__init__(
            contract_name="PriceAdapterRegistry",
            contract_address=contract_address,
        )

    @property
    def price_adapter_decimals(self) -> int:
        """Fetch the price adapter decimals from the registry."""
        return _call_view(self.contract.functions.priceAdapterDecimals())

    def get_price(self, asset: str, block: int | None = None) -> int:
        """Fetch the point-in-time price for a single asset.

        Args:
            asset: Token contract address.
            block: Optional block number for a historical ``eth_call``.

        Returns:
            Price scaled by ``price_adapter_decimals``.
        """
        return _call_view(
            self.contract.functions.getPrice(checksum_address(asset)),
            block_identifier=block,
        )

    def get_prices(
        self,
        block: int | None = None,
        assets: Iterable[str] | None = None,
        *,
        skip_unavailable: bool = False,
    ) -> dict[str, int]:
        """Fetch point-in-time prices for the investment universe (or a subset).

        Args:
            block: Optional block number for historical prices.
            assets: Optional token addresses to price. Defaults to the full
                whitelisted investment universe from ``OrionConfig``.
            skip_unavailable: If True, omit assets whose ``getPrice`` call fails
                (empty return / decode error, or custom reverts such as an
                unsupported asset at that block) instead of raising.

        Returns:
            Mapping of checksummed asset address to price (scaled by
            ``price_adapter_decimals``).
        """
        if assets is None:
            config = OrionConfig()
            assets = config.whitelisted_assets
        prices: dict[str, int] = {}
        for asset in assets:
            addr = checksum_address(asset)
            try:
                prices[addr] = self.get_price(addr, block=block)
            except (BadFunctionCallOutput, ContractLogicError):
                # Empty historical return, or custom reverts (e.g. unsupported
                # asset / missing adapter at that block).
                if not skip_unavailable:
                    raise
        return prices

    def price_history(
        self,
        start: datetime | int,
        end: datetime | int | None = None,
        interval: str = "1d",
        assets: Iterable[str] | None = None,
    ) -> list[dict]:
        """Sample PIT prices for whitelisted assets over a time range.

        No vault is required - prices come from the price adapter registry for
        the investment universe (or an optional subset). The SDK returns plain
        dicts; wrap in pandas in your notebook for return / distribution
        analysis. Public RPCs are rate-limited - use a dedicated ``SEPOLIA_RPC_URL`` /
        ``MAINNET_RPC_URL`` for long series.

        Samples before the registry was deployed, or days where no requested
        asset has a readable price, are omitted.

        Args:
            start: Start as ``datetime``, unix timestamp, or block number
                (ints ``>= 1_000_000_000`` are treated as timestamps).
            end: End bound (same types as ``start``). Defaults to latest block.
            interval: Sampling interval. Only ``"1d"`` (daily) is supported for now.
            assets: Optional token addresses to price. Defaults to the full
                whitelisted investment universe from ``OrionConfig``.

        Returns:
            List of ``{"timestamp", "block", "prices"}`` dicts where ``prices``
            maps checksummed asset address to price (scaled by
            ``price_adapter_decimals``).
        """
        if interval != "1d":
            raise ValueError(
                f"Unsupported interval {interval!r}. Only '1d' is supported."
            )

        if assets is None:
            assets = OrionConfig().whitelisted_assets
        asset_list = list(assets)

        points = self._daily_sample_points(start, end)
        if not points:
            return []

        deployed = self._earliest_code_block(points[0][1], points[-1][1])
        if deployed is None:
            return []

        result: list[dict] = []
        for timestamp, block in points:
            if block < deployed:
                continue
            prices = self.get_prices(
                block=block, assets=asset_list, skip_unavailable=True
            )
            if not prices:
                continue
            result.append(
                {
                    "timestamp": timestamp,
                    "block": block,
                    "prices": prices,
                }
            )
        return result


class LiquidityOrchestrator(OrionSmartContract):
    """LiquidityOrchestrator contract."""

    def __init__(self):
        """Initialize the LiquidityOrchestrator contract."""
        config = OrionConfig()
        contract_address = _call_view(config.contract.functions.liquidityOrchestrator())
        super().__init__(
            contract_name="LiquidityOrchestrator",
            contract_address=contract_address,
        )

    @property
    def target_buffer_ratio(self) -> int:
        """Fetch the target buffer ratio."""
        return _call_view(self.contract.functions.targetBufferRatio())

    @property
    def slippage_tolerance(self) -> int:
        """Fetch the slippage tolerance."""
        return _call_view(self.contract.functions.slippageTolerance())

    @property
    def epoch_duration(self) -> int:
        """Fetch the epoch duration in seconds."""
        return _call_view(self.contract.functions.epochDuration())

    @property
    def buffer_amount(self) -> int:
        """Fetch the current LO underlying buffer amount."""
        return _call_view(self.contract.functions.bufferAmount())

    @property
    def current_phase(self) -> int:
        """Fetch the current epoch phase enum value."""
        return _call_view(self.contract.functions.currentPhase())

    @property
    def epoch_counter(self) -> int:
        """Fetch the epoch counter."""
        return _call_view(self.contract.functions.epochCounter())

    @property
    def pending_protocol_fees(self) -> int:
        """Fetch pending protocol fees (underlying units)."""
        return _call_view(self.contract.functions.pendingProtocolFees())

    def get_epoch_state(self) -> dict:
        """Fetch the current epoch state struct as a dict."""
        state = _call_view(self.contract.functions.getEpochState())
        return {
            "vaultsEpoch": list(state[0]),
            "activeNettingFeeCoefficient": state[1],
            "activeRsFeeCoefficient": state[2],
            "vaultFeeModels": [
                {
                    "feeType": model[0],
                    "performanceFee": model[1],
                    "managementFee": model[2],
                    "highWaterMark": model[3],
                }
                for model in state[3]
            ],
            "epochStateCommitment": state[4],
        }

    def get_asset_prices(self, assets: Iterable[str]) -> list[int]:
        """Fetch LO-reported prices for the given assets."""
        checksummed = [checksum_address(a) for a in assets]
        return list(_call_view(self.contract.functions.getAssetPrices(checksummed)))

    def execution_adapter_of(self, asset: str, block: int | None = None) -> str:
        """Return the execution adapter address for ``asset``.

        Args:
            asset: Token contract address.
            block: Optional block number for a historical ``eth_call``.

        Raises:
            ValueError: If ``asset`` is not whitelisted (adapter is ``address(0)``).
        """
        adapter = _call_view(
            self.contract.functions.executionAdapterOf(checksum_address(asset)),
            block_identifier=block,
        )
        if adapter.lower() == ZERO_ADDRESS.lower():
            raise ValueError(f"Asset {checksum_address(asset)} is not whitelisted")
        return checksum_address(adapter)


class VaultFactory(OrionSmartContract):
    """VaultFactory contract."""

    def __init__(
        self,
        vault_type: str,
        contract_address: str | None = None,
    ):
        """Initialize the VaultFactory contract."""
        self.vault_type = vault_type

        if vault_type == VaultType.TRANSPARENT:
            contract_name = "TransparentVaultFactory"
            factory_getter = "transparentVaultFactory"
        elif vault_type == VaultType.ENCRYPTED:
            contract_name = "EncryptedVaultFactory"
            factory_getter = "encryptedVaultFactory"
        else:
            raise ValueError(f"Unsupported vault type: {vault_type}")

        if contract_address is None:
            config = OrionConfig()
            contract_address = _call_view(
                getattr(config.contract.functions, factory_getter)()
            )

        super().__init__(
            contract_name=contract_name,
            contract_address=contract_address,
        )

    def create_orion_vault(
        self,
        strategist_address: str,
        name: str,
        symbol: str,
        fee_type: int,
        performance_fee: int,
        management_fee: int,
        deposit_access_control: str = ZERO_ADDRESS,
        holder_access_control: str = ZERO_ADDRESS,
        transfer_access_control: str = ZERO_ADDRESS,
    ) -> TransactionResult:
        """Create an Orion vault for a given strategist address.

        Omitted ACL addresses default to ``address(0)`` (permissionless).
        """
        config = OrionConfig()

        progress_step("Verifying manager whitelist")
        strategist_address = validate_var(
            strategist_address,
            error_message=(
                "STRATEGIST_ADDRESS is invalid. "
                "Please provide a valid strategist address."
            ),
        )

        manager_private_key = validate_var(
            os.getenv("MANAGER_PRIVATE_KEY"),
            error_message=(
                "MANAGER_PRIVATE_KEY environment variable is missing or invalid. "
                "Please set MANAGER_PRIVATE_KEY in your .env file or as an environment variable. "
                "Follow the SDK Installation instructions to get one: https://sdk.orionfinance.ai/"
            ),
        )
        account = self.w3.eth.account.from_key(manager_private_key)
        validate_var(
            account.address,
            error_message="Invalid MANAGER_PRIVATE_KEY.",
        )

        if not config.is_whitelisted_manager(account.address):
            raise ValueError(
                f"Manager {account.address} is not whitelisted to create vaults. "
                "Please contact the Orion Finance team to get whitelisted."
            )

        if len(name.encode("utf-8")) > 26:
            raise ValueError(f"Vault name '{name}' exceeds maximum length of 26 bytes.")

        if len(symbol.encode("utf-8")) > 4:
            raise ValueError(
                f"Vault symbol '{symbol}' exceeds maximum length of 4 bytes."
            )

        if performance_fee > MAX_PERFORMANCE_FEE:
            raise ValueError(
                f"Performance fee {performance_fee} exceeds maximum {MAX_PERFORMANCE_FEE}"
            )

        if management_fee > MAX_MANAGEMENT_FEE:
            raise ValueError(
                f"Management fee {management_fee} exceeds maximum {MAX_MANAGEMENT_FEE}"
            )

        require_system_idle("deploy vault")

        progress_step("Estimating gas and checking ETH balance")
        account = self.w3.eth.account.from_key(manager_private_key)
        nonce = self.w3.eth.get_transaction_count(account.address, "pending")

        create_vault_args = (
            strategist_address,
            name,
            symbol,
            fee_type,
            performance_fee,
            management_fee,
            checksum_address(deposit_access_control),
            checksum_address(holder_access_control),
            checksum_address(transfer_access_control),
        )

        gas_estimate = self.contract.functions.createVault(
            *create_vault_args,
        ).estimate_gas({"from": account.address, "nonce": nonce})
        gas_limit = gas_limit_with_buffer(gas_estimate)

        fee_params = tx_fee_params(self.w3)
        tx = build_tx(
            self.w3,
            self.contract.functions.createVault(*create_vault_args),
            {"from": account.address, "nonce": nonce, "gas": gas_limit},
            fee_params,
        )
        if "gasPrice" in tx:
            fee_cap = tx["gasPrice"]
        else:
            fee_cap = (
                fee_params["maxFeePerGas"]
                if "maxFeePerGas" in fee_params
                else fee_params["gasPrice"]
            )
        estimated_cost = gas_limit * fee_cap
        balance = self.w3.eth.get_balance(account.address)

        if balance < estimated_cost:
            required_eth = self.w3.from_wei(estimated_cost, "ether")
            available_eth = self.w3.from_wei(balance, "ether")
            raise ValueError(
                f"Insufficient ETH balance. Required: {required_eth} ETH, Available: {available_eth} ETH"
            )

        signed = account.sign_transaction(tx)
        progress_step("Broadcasting createVault transaction")
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        tx_hash_hex = tx_hash.hex()

        progress_step("Waiting for confirmation")
        try:
            receipt = self._wait_for_transaction_receipt(tx_hash_hex)
        except Exception as e:
            error_str = str(e)
            if "0xea8e4eb5" in error_str:
                raise ValueError(
                    f"Transaction reverted: Manager {account.address} is not whitelisted to create vaults."
                )
            raise e

        # Check if transaction was successful
        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )

        # Decode logs from the transaction receipt
        decoded_logs = self._decode_logs(receipt)

        return TransactionResult(
            tx_hash=tx_hash_hex, receipt=receipt, decoded_logs=decoded_logs
        )

    def get_vault_address_from_result(self, result: TransactionResult) -> str | None:
        """Extract the vault address from OrionVaultCreated event in the transaction result."""
        if not result.decoded_logs:
            return None

        for log in result.decoded_logs:
            if log.get("event") == "OrionVaultCreated":
                return log["args"].get("vault")

        return None


class OrionVault(OrionSmartContract):
    """OrionVault contract."""

    def __init__(self, contract_name: str, contract_address: str | None = None):
        """Initialize the OrionVault contract.

        Args:
            contract_name: onchain contract name (ABI key).
            contract_address: Vault address. If omitted, uses ``ORION_VAULT_ADDRESS``.
        """
        if contract_address is None:
            contract_address = validate_var(
                os.getenv("ORION_VAULT_ADDRESS"),
                error_message=(
                    "ORION_VAULT_ADDRESS environment variable is missing or invalid. "
                    "Pass contract_address=... or set ORION_VAULT_ADDRESS in your .env. "
                    "Please follow the SDK Installation instructions: https://sdk.orionfinance.ai/"
                ),
            )
        else:
            contract_address = validate_var(
                contract_address,
                error_message="Vault contract_address is missing or invalid.",
            )

        contract_address = checksum_address(contract_address)

        # Validate that the address is a registered Orion vault (transparent or encrypted)
        config = OrionConfig()
        if not config.is_orion_vault(contract_address):
            raise ValueError(
                f"The address {contract_address} is NOT a valid Orion vault registered "
                "in the OrionConfig contract. Please check your ORION_VAULT_ADDRESS."
            )

        super().__init__(contract_name, contract_address)

    @property
    def name(self) -> str:
        """Fetch the vault ERC-20 name."""
        cached = getattr(self, "_cached_name", None)
        if cached is not None:
            return cached
        value = _call_view(self.contract.functions.name())
        self._cached_name = value
        return value

    @property
    def symbol(self) -> str:
        """Fetch the vault ERC-20 symbol."""
        cached = getattr(self, "_cached_symbol", None)
        if cached is not None:
            return cached
        value = _call_view(self.contract.functions.symbol())
        self._cached_symbol = value
        return value

    @property
    def decimals(self) -> int:
        """Fetch the vault share token decimals."""
        cached = getattr(self, "_cached_decimals", None)
        if cached is not None:
            return cached
        value = _call_view(self.contract.functions.decimals())
        self._cached_decimals = value
        return value

    @property
    def max_performance_fee(self) -> int:
        """Fetch the maximum performance fee allowed from the vault contract."""
        return _call_view(self.contract.functions.MAX_PERFORMANCE_FEE())

    @property
    def max_management_fee(self) -> int:
        """Fetch the maximum management fee allowed from the vault contract."""
        return _call_view(self.contract.functions.MAX_MANAGEMENT_FEE())

    @property
    def manager_address(self) -> str:
        """Fetch the manager address."""
        return _call_view(self.contract.functions.manager())

    @property
    def strategist_address(self) -> str:
        """Fetch the strategist address."""
        return _call_view(self.contract.functions.strategist())

    @property
    def is_decommissioning(self) -> bool:
        """Check if the vault is in decommissioning mode."""
        return _call_view(self.contract.functions.isDecommissioning())

    @property
    def active_fee_model(self) -> dict:
        """Fetch the currently active fee model (struct FeeModel)."""
        model = _call_view(self.contract.functions.activeFeeModel())
        return {
            "feeType": model[0],
            "performanceFee": model[1],
            "managementFee": model[2],
            "highWaterMark": model[3],
        }

    def pending_deposit(self, fulfill_batch_size: int | None = None) -> int:
        """Get total pending deposit amount across all users."""
        if fulfill_batch_size is None:
            config = OrionConfig()
            fulfill_batch_size = config.max_fulfill_batch_size
        return _call_view(self.contract.functions.pendingDeposit(fulfill_batch_size))

    def pending_redeem(self, fulfill_batch_size: int | None = None) -> int:
        """Get total pending redemption shares across all users."""
        if fulfill_batch_size is None:
            config = OrionConfig()
            fulfill_batch_size = config.max_fulfill_batch_size
        return _call_view(self.contract.functions.pendingRedeem(fulfill_batch_size))

    def pending_deposit_count(self) -> int:
        """Get the number of pending deposit requests."""
        return _call_view(self.contract.functions.pendingDepositCount())

    def pending_redeem_count(self) -> int:
        """Get the number of pending redeem requests."""
        return _call_view(self.contract.functions.pendingRedeemCount())

    def pending_redeem_batch(
        self, fulfill_batch_size: int | None = None
    ) -> tuple[list[str], list[int]]:
        """Fetch a batch of pending redeem owners and share amounts."""
        if fulfill_batch_size is None:
            config = OrionConfig()
            fulfill_batch_size = config.max_fulfill_batch_size
        owners, shares = _call_view(
            self.contract.functions.pendingRedeemBatch(fulfill_batch_size)
        )
        return list(owners), list(shares)

    @property
    def deposit_access_control(self) -> str:
        """Fetch the deposit access control contract address (``address(0)`` if none)."""
        return _call_view(self.contract.functions.depositAccessControl())

    @property
    def holder_access_control(self) -> str:
        """Fetch the holder access control contract address (``address(0)`` if none)."""
        return _call_view(self.contract.functions.holderAccessControl())

    @property
    def transfer_access_control(self) -> str:
        """Fetch the transfer access control contract address (``address(0)`` if none)."""
        return _call_view(self.contract.functions.transferAccessControl())

    @property
    def asset(self) -> str:
        """Fetch the vault underlying asset address."""
        return _call_view(self.contract.functions.asset())

    def balance_of(self, account: str) -> int:
        """Fetch vault share balance for an account."""
        return _call_view(self.contract.functions.balanceOf(checksum_address(account)))

    @property
    def total_supply(self) -> int:
        """Fetch vault share total supply."""
        return _call_view(self.contract.functions.totalSupply())

    def total_supply_at(self, block: int) -> int:
        """Fetch ``totalSupply`` at a historical block."""
        return _call_view(self.contract.functions.totalSupply(), block_identifier=block)

    def allowance(self, owner: str, spender: str) -> int:
        """Fetch vault share allowance."""
        return _call_view(
            self.contract.functions.allowance(
                checksum_address(owner),
                checksum_address(spender),
            )
        )

    def convert_to_shares(self, assets: int, block: int | None = None) -> int:
        """Convert assets to shares."""
        return _call_view(
            self.contract.functions.convertToShares(assets),
            block_identifier=block,
        )

    def preview_redeem(self, shares: int) -> int:
        """Preview assets received for redeeming ``shares``."""
        return _call_view(self.contract.functions.previewRedeem(shares))

    def max_mint(self, receiver: str) -> int:
        """Fetch max mint for ``receiver``."""
        return _call_view(self.contract.functions.maxMint(checksum_address(receiver)))

    def max_redeem(self, owner: str) -> int:
        """Fetch max redeem for ``owner``."""
        return _call_view(self.contract.functions.maxRedeem(checksum_address(owner)))

    def max_withdraw(self, owner: str) -> int:
        """Fetch max withdraw for ``owner``."""
        return _call_view(self.contract.functions.maxWithdraw(checksum_address(owner)))

    def _execute_vault_tx(
        self,
        contract_fn_call,
        key_env: str = "MANAGER_PRIVATE_KEY",
        error_msg: str = "Private key missing for transaction.",
        gas_limit: int | None = None,
    ) -> TransactionResult:
        """Execute a vault transaction with the given contract function call.

        Args:
            contract_fn_call: The contract function call (e.g., self.contract.functions.requestDeposit(assets))
            key_env: Environment variable name for the private key (default: "MANAGER_PRIVATE_KEY")
            error_msg: Error message for validation
            gas_limit: Optional gas limit for the transaction

        Returns:
            TransactionResult with transaction hash, receipt, and decoded logs
        """
        progress_step("Building transaction")
        private_key = validate_var(os.getenv(key_env), error_msg)
        account = self.w3.eth.account.from_key(private_key)
        nonce = self.w3.eth.get_transaction_count(account.address, "pending")

        if gas_limit is None:
            gas_limit = gas_limit_with_buffer(
                contract_fn_call.estimate_gas({"from": account.address, "nonce": nonce})
            )
        tx = build_tx(
            self.w3,
            contract_fn_call,
            {"from": account.address, "nonce": nonce, "gas": gas_limit},
        )
        signed = account.sign_transaction(tx)
        progress_step("Broadcasting transaction")
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        progress_step("Waiting for confirmation")
        receipt = self._wait_for_transaction_receipt(tx_hash.hex())

        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )

        decoded_logs = self._decode_logs(receipt)

        return TransactionResult(
            tx_hash=tx_hash.hex(),
            receipt=receipt,
            decoded_logs=decoded_logs,
        )

    def request_deposit(
        self, assets: int, *, key_env: str = "LP_PRIVATE_KEY"
    ) -> TransactionResult:
        """Submit an asynchronous deposit request (signed with LP key by default)."""
        return self._execute_vault_tx(
            self.contract.functions.requestDeposit(assets),
            key_env=key_env,
            error_msg=f"{key_env} missing for deposit request.",
        )

    def request_deposit_for(
        self, beneficiary: str, assets: int, *, key_env: str = "LP_PRIVATE_KEY"
    ) -> TransactionResult:
        """Submit a deposit request credited to ``beneficiary``."""
        return self._execute_vault_tx(
            self.contract.functions.requestDepositFor(
                checksum_address(beneficiary), assets
            ),
            key_env=key_env,
            error_msg=f"{key_env} missing for deposit request.",
        )

    def cancel_deposit_request(
        self, amount: int, *, key_env: str = "LP_PRIVATE_KEY"
    ) -> TransactionResult:
        """Cancel a previously submitted deposit request."""
        return self._execute_vault_tx(
            self.contract.functions.cancelDepositRequest(amount),
            key_env=key_env,
            error_msg=f"{key_env} missing for cancellation.",
        )

    def request_redeem(
        self, shares: int, *, key_env: str = "LP_PRIVATE_KEY"
    ) -> TransactionResult:
        """Submit a redemption request."""
        return self._execute_vault_tx(
            self.contract.functions.requestRedeem(shares),
            key_env=key_env,
            error_msg=f"{key_env} missing for redeem request.",
        )

    def cancel_redeem_request(
        self, shares: int, *, key_env: str = "LP_PRIVATE_KEY"
    ) -> TransactionResult:
        """Cancel a previously submitted redemption request."""
        return self._execute_vault_tx(
            self.contract.functions.cancelRedeemRequest(shares),
            key_env=key_env,
            error_msg=f"{key_env} missing for cancellation.",
        )

    def redeem(
        self,
        shares: int,
        receiver: str,
        owner: str,
        *,
        key_env: str = "LP_PRIVATE_KEY",
    ) -> TransactionResult:
        """Sync ERC-4626 redeem — only allowed when the vault is decommissioned."""
        config = OrionConfig()
        if not config.is_decommissioned_vault(self.contract_address):
            raise ValueError(
                "Sync redeem is only available for decommissioned vaults. "
                "Use request_redeem while the vault is active."
            )
        return self._execute_vault_tx(
            self.contract.functions.redeem(
                shares,
                checksum_address(receiver),
                checksum_address(owner),
            ),
            key_env=key_env,
            error_msg=f"{key_env} missing for redeem.",
        )

    def approve_shares(
        self, spender: str, amount: int, *, key_env: str = "LP_PRIVATE_KEY"
    ) -> TransactionResult:
        """Approve ``spender`` to transfer vault shares."""
        return self._execute_vault_tx(
            self.contract.functions.approve(checksum_address(spender), amount),
            key_env=key_env,
            error_msg=f"{key_env} missing for share approve.",
        )

    def transfer_shares(
        self, to: str, amount: int, *, key_env: str = "LP_PRIVATE_KEY"
    ) -> TransactionResult:
        """Transfer vault shares."""
        return self._execute_vault_tx(
            self.contract.functions.transfer(checksum_address(to), amount),
            key_env=key_env,
            error_msg=f"{key_env} missing for share transfer.",
        )

    def transfer_from_shares(
        self,
        from_address: str,
        to: str,
        amount: int,
        *,
        key_env: str = "LP_PRIVATE_KEY",
    ) -> TransactionResult:
        """Transfer vault shares via allowance."""
        return self._execute_vault_tx(
            self.contract.functions.transferFrom(
                checksum_address(from_address),
                checksum_address(to),
                amount,
            ),
            key_env=key_env,
            error_msg=f"{key_env} missing for share transferFrom.",
        )

    def update_strategist(self, new_strategist_address: str) -> TransactionResult:
        """Update the strategist address for the vault."""
        require_system_idle("update strategist")

        manager_private_key = validate_var(
            os.getenv("MANAGER_PRIVATE_KEY"),
            error_message=(
                "MANAGER_PRIVATE_KEY environment variable is missing or invalid. "
                "Please set MANAGER_PRIVATE_KEY in your .env file or as an environment variable. "
                "Follow the SDK Installation instructions to get one: https://sdk.orionfinance.ai/"
            ),
        )

        account = self.w3.eth.account.from_key(manager_private_key)
        # Validate that the signer is the manager
        if account.address != self.manager_address:
            raise ValueError(
                f"Signer {account.address} is not the vault manager {self.manager_address}. Cannot update strategist."
            )

        nonce = self.w3.eth.get_transaction_count(account.address, "pending")

        update_call = self.contract.functions.updateStrategist(new_strategist_address)
        gas_limit = gas_limit_with_buffer(
            update_call.estimate_gas({"from": account.address, "nonce": nonce})
        )
        tx = build_tx(
            self.w3,
            update_call,
            {
                "from": account.address,
                "nonce": nonce,
                "gas": gas_limit,
            },
        )

        signed = account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        tx_hash_hex = tx_hash.hex()

        receipt = self._wait_for_transaction_receipt(tx_hash_hex)

        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )

        decoded_logs = self._decode_logs(receipt)

        return TransactionResult(
            tx_hash=tx_hash_hex, receipt=receipt, decoded_logs=decoded_logs
        )

    def update_fee_model(
        self, fee_type: int, performance_fee: int, management_fee: int
    ) -> TransactionResult:
        """Schedule a fee-model change for the vault.

        Stores the new rates immediately and sets ``newFeeRatesTimestamp`` to
        ``block.timestamp + OrionConfig.fee_change_cooldown_duration``. Until
        that timestamp, ``active_fee_model`` still returns the previous fees
        (LP griefing protection).
        """
        require_system_idle("update fee model")

        if performance_fee > self.max_performance_fee:
            raise ValueError(
                f"Performance fee {performance_fee} exceeds maximum {self.max_performance_fee}"
            )

        if management_fee > self.max_management_fee:
            raise ValueError(
                f"Management fee {management_fee} exceeds maximum {self.max_management_fee}"
            )

        manager_private_key = validate_var(
            os.getenv("MANAGER_PRIVATE_KEY"),
            error_message=(
                "MANAGER_PRIVATE_KEY environment variable is missing or invalid. "
                "Please set MANAGER_PRIVATE_KEY in your .env file or as an environment variable. "
                "Follow the SDK Installation instructions to get one: https://sdk.orionfinance.ai/"
            ),
        )

        account = self.w3.eth.account.from_key(manager_private_key)
        # Validate that the signer is the manager
        if account.address != self.manager_address:
            raise ValueError(
                f"Signer {account.address} is not the vault manager {self.manager_address}. Cannot update fee model."
            )

        nonce = self.w3.eth.get_transaction_count(account.address, "pending")

        fee_call = self.contract.functions.updateFeeModel(
            fee_type, performance_fee, management_fee
        )
        gas_limit = gas_limit_with_buffer(
            fee_call.estimate_gas({"from": account.address, "nonce": nonce})
        )
        tx = build_tx(
            self.w3,
            fee_call,
            {
                "from": account.address,
                "nonce": nonce,
                "gas": gas_limit,
            },
        )

        signed = account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        tx_hash_hex = tx_hash.hex()

        receipt = self._wait_for_transaction_receipt(tx_hash_hex)

        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )

        decoded_logs = self._decode_logs(receipt)

        return TransactionResult(
            tx_hash=tx_hash_hex, receipt=receipt, decoded_logs=decoded_logs
        )

    @property
    def total_assets(self) -> int:
        """Fetch the total assets of the vault."""
        return _call_view(self.contract.functions.totalAssets())

    def total_assets_at(self, block: int) -> int:
        """Fetch ``totalAssets`` at a historical block."""
        return _call_view(self.contract.functions.totalAssets(), block_identifier=block)

    @property
    def pending_vault_fees(self) -> float:
        """Fetch the pending vault fees in the underlying asset."""
        config = OrionConfig()
        decimals = config.token_decimals(config.underlying_asset)
        return _call_view(self.contract.functions.pendingVaultFees()) / 10**decimals

    def transfer_manager_fees(self, amount: int) -> TransactionResult:
        """Transfer manager fees (claimVaultFees)."""
        require_system_idle("transfer manager fees")

        manager_private_key = validate_var(
            os.getenv("MANAGER_PRIVATE_KEY"),
            error_message=(
                "MANAGER_PRIVATE_KEY environment variable is missing or invalid. "
                "Please set MANAGER_PRIVATE_KEY in your .env file or as an environment variable. "
                "Follow the SDK Installation instructions to get one: https://sdk.orionfinance.ai/"
            ),
        )
        account = self.w3.eth.account.from_key(manager_private_key)
        if account.address != self.manager_address:
            raise ValueError(
                f"Signer {account.address} is not the vault manager "
                f"{self.manager_address}. Cannot claim fees."
            )

        nonce = self.w3.eth.get_transaction_count(account.address, "pending")

        claim_call = self.contract.functions.claimVaultFees(amount)
        gas_limit = gas_limit_with_buffer(
            claim_call.estimate_gas({"from": account.address, "nonce": nonce})
        )
        tx = build_tx(
            self.w3,
            claim_call,
            {
                "from": account.address,
                "nonce": nonce,
                "gas": gas_limit,
            },
        )
        signed = account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        receipt = self._wait_for_transaction_receipt(tx_hash.hex())
        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )
        return TransactionResult(
            tx_hash=tx_hash.hex(),
            receipt=receipt,
            decoded_logs=self._decode_logs(receipt),
        )

    @property
    def share_price(self) -> int:
        """Fetch the current share price, matching sdk-ts ``sharePrice()``.

        ``0`` when ``totalSupply`` is 0; otherwise
        ``(totalAssets * 10**18) / totalSupply``.
        """
        block = call_with_rpc_retry(lambda: self.w3.eth.block_number)
        return _share_price_from_totals(
            self.total_assets_at(block), self.total_supply_at(block)
        )

    def share_price_at(self, block: int) -> int:
        """Fetch the share price at a historical block, matching sdk-ts ``sharePrice()``."""
        try:
            total_assets = self.total_assets_at(block)
            total_supply = self.total_supply_at(block)
        except BadFunctionCallOutput as exc:
            raise ValueError(
                f"Could not read share price at block {block} for "
                f"{self.contract_address}. The vault may not have been deployed yet."
            ) from exc
        return _share_price_from_totals(total_assets, total_supply)

    def convert_to_assets(self, shares: int, block: int | None = None) -> int:
        """Convert shares to assets.

        Args:
            shares: Share amount in vault share units.
            block: Optional block number for a historical ``eth_call``.
        """
        return _call_view(
            self.contract.functions.convertToAssets(shares),
            block_identifier=block,
        )

    def get_portfolio(self, block: int | None = None) -> dict | bytes:
        """Get the vault portfolio.

        Args:
            block: Optional block number for a historical ``eth_call``.

        Returns:
            Transparent vaults: mapping of token address to shares.
            Encrypted vaults: opaque OrionCiphertext ``bytes`` (subclass override).
        """
        tokens, values = _call_view(
            self.contract.functions.getPortfolio(), block_identifier=block
        )
        return dict(zip(tokens, values, strict=True))

    def share_price_history(
        self,
        start: datetime | int,
        end: datetime | int | None = None,
        interval: str = "1d",
    ) -> list[dict]:
        """Sample vault share price over a time range (onchain ``eth_call`` at each point).

        The SDK returns plain dicts; wrap in pandas in your notebook for correlation
        analysis. Public RPCs are rate-limited - use a dedicated ``SEPOLIA_RPC_URL`` /
        ``MAINNET_RPC_URL`` for
        long series.

        Args:
            start: Start as ``datetime``, unix timestamp, or block number
                (ints ``>= 1_000_000_000`` are treated as timestamps).
            end: End bound (same types as ``start``). Defaults to latest block.
            interval: Sampling interval. Only ``"1d"`` (daily) is supported for now.

        Returns:
            List of ``{"timestamp", "block", "share_price"}`` dicts (unix timestamp,
            block number, share price in underlying units). Points before the
            vault was deployed are omitted.
        """
        if interval != "1d":
            raise ValueError(
                f"Unsupported interval {interval!r}. Only '1d' is supported."
            )

        points = self._daily_sample_points(start, end)
        if not points:
            return []

        deployed = self._earliest_code_block(points[0][1], points[-1][1])
        if deployed is None:
            return []

        result: list[dict] = []
        for timestamp, block in points:
            if block < deployed:
                continue
            share_price = self.share_price_at(block)
            result.append(
                {
                    "timestamp": timestamp,
                    "block": block,
                    "share_price": share_price,
                }
            )
        return result

    def _portfolio_position_values(
        self,
        portfolio: dict[str, int] | None = None,
        block: int | None = None,
    ) -> dict[str, int]:
        """Value each portfolio position using PIT prices from the registry.

        Position value in underlying base units (same scaling as ``total_assets``):

        ``shares * price * 10**underlying_decimals
          / (10**price_adapter_decimals * 10**token_decimals)``

        ``getPortfolio`` balances and ``OrionConfig.token_decimals`` are both in
        raw ERC-20 base units; registry prices are scaled by
        ``price_adapter_decimals`` as ~underlying per 1 whole token.

        Args:
            portfolio: Optional token→shares map. Defaults to ``get_portfolio``.
            block: Optional block for historical portfolio and oracle prices.
        """
        if portfolio is None:
            raw_portfolio = self.get_portfolio(block=block)
            if isinstance(raw_portfolio, bytes):
                raise TypeError(
                    "Encrypted vault portfolios are opaque ciphertext; "
                    "pass an explicit token→shares mapping or use a transparent vault."
                )
            portfolio = cast(dict[str, int], raw_portfolio)
        if not portfolio:
            return {}

        config = OrionConfig()
        underlying_decimals = config.token_decimals(config.underlying_asset)
        registry = PriceAdapterRegistry()
        prices = registry.get_prices(block=block, assets=portfolio.keys())
        price_scale = 10**registry.price_adapter_decimals
        underlying_scale = 10**underlying_decimals

        # Normalize price keys for lookup (checksum + lowercase)
        price_by_lower = {addr.lower(): price for addr, price in prices.items()}

        values: dict[str, int] = {}
        for token, shares in portfolio.items():
            checksum = checksum_address(token)
            if checksum.lower() not in price_by_lower:
                raise ValueError(
                    f"No PIT price for portfolio token {checksum}. "
                    "Token may not be in the investment universe."
                )
            price = price_by_lower[checksum.lower()]
            token_scale = 10 ** config.token_decimals(checksum)
            values[checksum] = (int(shares) * int(price) * underlying_scale) // (
                price_scale * token_scale
            )
        return values

    def point_in_time_total_assets(self, block: int | None = None) -> int:
        """Estimate vault TVL from portfolio shares and PIT oracle prices.

        Args:
            block: Optional block for historical ``getPortfolio`` and prices.

        Returns:
            Sum of position values in underlying base units (same scaling as
            ``total_assets``). Uses ``OrionConfig.token_decimals`` for each
            holding and for the vault underlying.
        """
        return sum(self._portfolio_position_values(block=block).values())

    def get_portfolio_pct_tvl(self, block: int | None = None) -> dict[str, float]:
        """Portfolio weights as fractions of PIT TVL (sum to ~1.0).

        Combines ``get_portfolio()`` with ``PriceAdapterRegistry.get_prices()``,
        normalizing each holding by its token decimals.

        Args:
            block: Optional block for historical portfolio and prices.

        Returns:
            Mapping of checksummed token address to weight in [0, 1]. Empty if
            the portfolio is empty or PIT total is zero.
        """
        position_values = self._portfolio_position_values(block=block)
        total = sum(position_values.values())
        if total <= 0:
            return {}
        return {token: value / total for token, value in position_values.items()}

    def _set_access_control(
        self, setter_name: str, access_control_address: str, action: str
    ) -> TransactionResult:
        """Set a vault access-control address. Manager signer; protocol must be idle."""
        require_system_idle(action)

        manager_private_key = validate_var(
            os.getenv("MANAGER_PRIVATE_KEY"),
            error_message="MANAGER_PRIVATE_KEY environment variable is missing or invalid.",
        )
        account = self.w3.eth.account.from_key(manager_private_key)
        if account.address != self.manager_address:
            raise ValueError(
                f"Signer {account.address} is not the vault manager {self.manager_address}. Cannot {action}."
            )

        nonce = self.w3.eth.get_transaction_count(account.address, "pending")
        setter = getattr(self.contract.functions, setter_name)
        setter_call = setter(checksum_address(access_control_address))
        gas_limit = gas_limit_with_buffer(
            setter_call.estimate_gas({"from": account.address, "nonce": nonce})
        )
        tx = build_tx(
            self.w3,
            setter_call,
            {
                "from": account.address,
                "nonce": nonce,
                "gas": gas_limit,
            },
        )

        signed = account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        tx_hash_hex = tx_hash.hex()
        receipt = self._wait_for_transaction_receipt(tx_hash_hex)
        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )
        return TransactionResult(
            tx_hash=tx_hash_hex,
            receipt=receipt,
            decoded_logs=self._decode_logs(receipt),
        )

    def set_deposit_access_control(
        self, access_control_address: str
    ) -> TransactionResult:
        """Set the deposit access control contract address."""
        return self._set_access_control(
            "setDepositAccessControl",
            access_control_address,
            "set deposit access control",
        )

    def set_holder_access_control(
        self, access_control_address: str
    ) -> TransactionResult:
        """Set the holder access control contract address."""
        return self._set_access_control(
            "setHolderAccessControl",
            access_control_address,
            "set holder access control",
        )

    def set_transfer_access_control(
        self, access_control_address: str
    ) -> TransactionResult:
        """Set the transfer access control contract address."""
        return self._set_access_control(
            "setTransferAccessControl",
            access_control_address,
            "set transfer access control",
        )

    def pending_underlying_claim(self, account: str) -> int:
        """Fetch escrowed underlying claimable by ``account`` (failed fulfill)."""
        return _call_view(
            self.contract.functions.pendingUnderlyingClaim(checksum_address(account))
        )

    def claim_underlying(self, *, key_env: str = "LP_PRIVATE_KEY") -> TransactionResult:
        """Claim escrowed underlying after a failed deposit or redemption fulfill."""
        return self._execute_vault_tx(
            self.contract.functions.claimUnderlying(),
            key_env=key_env,
            error_msg=f"{key_env} missing for claim underlying.",
        )

    def total_pending_share_claims(self) -> int:
        """Fetch total vault shares escrowed for later claimShares."""
        return _call_view(self.contract.functions.totalPendingShareClaims())

    def pending_share_claim(self, account: str) -> int:
        """Fetch escrowed shares claimable by ``account`` (holder ACL)."""
        return _call_view(
            self.contract.functions.pendingShareClaim(checksum_address(account))
        )

    def claim_shares(self, *, key_env: str = "LP_PRIVATE_KEY") -> TransactionResult:
        """Claim escrowed vault shares after the holder ACL allows holding them."""
        return self._execute_vault_tx(
            self.contract.functions.claimShares(),
            key_env=key_env,
            error_msg=f"{key_env} missing for claim shares.",
        )

    def max_deposit(self, receiver: str) -> int:
        """Fetch the maximum deposit amount for a receiver."""
        return _call_view(
            self.contract.functions.maxDeposit(checksum_address(receiver))
        )

    def _acl_allows(
        self,
        getter_name: str,
        abi_name: str,
        fn_name: str,
        *call_args: str | bytes | int,
        block: int | None = None,
    ) -> bool:
        """Return True if the ACL is unset/missing, else call the ACL view.

        ACL contracts are invoked as the vault (``eth_call`` ``from`` = vault),
        matching on-chain ``msg.sender`` when the vault queries the ACL.
        """
        try:
            getter = getattr(self.contract.functions, getter_name)
            access_control_address = _call_view(getter(), block_identifier=block)
        except AttributeError:
            return True
        if access_control_address == ZERO_ADDRESS:
            return True
        access_control = self.w3.eth.contract(
            address=access_control_address,
            abi=load_contract_abi(abi_name),
        )
        return _call_view(
            getattr(access_control.functions, fn_name)(*call_args),
            block_identifier=block,
            tx={"from": self.contract_address},
        )

    def can_request_deposit(self, user: str, data: bytes = b"") -> bool:
        """Check if a user is allowed to request a deposit.

        Requires both the deposit ACL and the holder ACL when those contracts
        are set. An unset ACL (zero address) is treated as permissionless.
        """
        user = checksum_address(user)
        block = call_with_rpc_retry(lambda: self.w3.eth.block_number)
        if not self._acl_allows(
            "depositAccessControl",
            "IOrionDepositAccessControl",
            "canRequestDeposit",
            user,
            data,
            block=block,
        ):
            return False
        return self._acl_allows(
            "holderAccessControl",
            "IOrionHolderAccessControl",
            "canHoldShares",
            user,
            block=block,
        )

    def can_hold_shares(self, account: str) -> bool:
        """Check if ``account`` may hold vault shares.

        If no holder access control is set (zero address), returns True.
        """
        return self._acl_allows(
            "holderAccessControl",
            "IOrionHolderAccessControl",
            "canHoldShares",
            checksum_address(account),
        )

    def can_transfer_shares(
        self, from_address: str, to: str, value: int, data: bytes = b""
    ) -> bool:
        """Check if a share transfer from ``from_address`` to ``to`` is allowed.

        If no transfer access control is set (zero address), returns True.
        On-chain signature is ``canTransferShares(address from, address to, uint256 value, bytes data)``.
        """
        return self._acl_allows(
            "transferAccessControl",
            "IOrionTransferAccessControl",
            "canTransferShares",
            checksum_address(from_address),
            checksum_address(to),
            value,
            data,
        )


class OrionTransparentVault(OrionVault):
    """OrionTransparentVault contract."""

    def __init__(self, contract_address: str | None = None):
        """Initialize the OrionTransparentVault contract.

        Args:
            contract_address: Vault address. If omitted, uses ``ORION_VAULT_ADDRESS``.
        """
        super().__init__("OrionTransparentVault", contract_address=contract_address)

    def get_intent(self, block: int | None = None) -> dict[str, float]:
        """Fetch the strategist intent as fractional weights (sum ≈ 1).

        onchain weights are scaled by ``OrionConfig.strategist_intent_decimals``.
        Returns an empty dict when no intent is set. Compare with
        ``get_portfolio_pct_tvl()`` to see expected rebalancing.

        Args:
            block: Optional block number for a historical ``eth_call``.
        """
        tokens, weights = _call_view(
            self.contract.functions.getIntent(), block_identifier=block
        )
        if not tokens:
            return {}
        config = OrionConfig()
        scale = 10**config.strategist_intent_decimals
        return {
            checksum_address(token): int(weight) / scale
            for token, weight in zip(tokens, weights, strict=True)
        }

    def intent_history(
        self,
        start: datetime | int,
        end: datetime | int | None = None,
    ) -> list[dict]:
        """Reconstruct transparent intent submits from ``OrderSubmitted`` logs.

        Sparse event series (one row per submit). Forward-fill onto a daily
        index in your analysis notebook for IC / exposure studies.

        Args:
            start: Start as ``datetime``, unix timestamp, or block number.
                Datetime / unix starts exclude events whose block timestamp is
                earlier than ``start`` (``_resolve_block`` may select an earlier
                block). Block-number starts are inclusive of that block.
            end: End bound (same types as ``start``). Defaults to latest block.

        Returns:
            List of ``{"timestamp", "block", "tx", "intent"}`` dicts where
            ``intent`` maps checksummed token address → fractional weight.
        """
        from .events import get_order_submitted_events

        start_block = self._resolve_block(start)
        end_block = (
            call_with_rpc_retry(lambda: self.w3.eth.block_number)
            if end is None
            else self._resolve_block(end)
        )
        if end_block < start_block:
            raise ValueError(
                f"end block ({end_block}) is before start block ({start_block})"
            )

        min_ts: int | None = None
        if isinstance(start, datetime):
            aware = (
                start
                if start.tzinfo is not None
                else start.replace(tzinfo=timezone.utc)
            )
            min_ts = int(aware.timestamp())
        elif isinstance(start, int) and start >= _TIMESTAMP_THRESHOLD:
            min_ts = start

        config = OrionConfig()
        scale = 10**config.strategist_intent_decimals
        events = get_order_submitted_events(
            self.w3,
            self.contract_address,
            from_block=start_block,
            to_block=end_block,
        )
        result: list[dict] = []
        for ev in events:
            block = int(ev["blockNumber"])
            ts = int(get_block(self.w3, block)["timestamp"])
            if min_ts is not None and ts < min_ts:
                continue
            assets = ev["assets"]
            weights = ev["weights"]
            intent = {
                checksum_address(token): int(weight) / scale
                for token, weight in zip(assets, weights, strict=True)
            }
            result.append(
                {
                    "timestamp": ts,
                    "block": block,
                    "tx": ev.get("transactionHash"),
                    "intent": intent,
                }
            )
        return result

    def submit_order_intent(
        self,
        order_intent: dict[str, int],
    ) -> TransactionResult | None:
        """Submit a portfolio order intent.

        Skips the broadcast (returns ``None``) when the proposed scaled weights
        already match onchain ``getIntent()``.

        Args:
            order_intent: Dictionary mapping token addresses to values

        Returns:
            TransactionResult, or ``None`` if the intent is unchanged.
        """
        require_system_idle("submit order intent")

        strategist_private_key = validate_var(
            os.getenv("STRATEGIST_PRIVATE_KEY"),
            error_message=(
                "STRATEGIST_PRIVATE_KEY environment variable is missing or invalid. "
                "Please set STRATEGIST_PRIVATE_KEY in your .env file or as an environment variable. "
                "Follow the SDK Installation instructions to get one: https://sdk.orionfinance.ai/"
            ),
        )

        account = self.w3.eth.account.from_key(strategist_private_key)
        progress_step("Verifying strategist signer")
        # Validate that the signer is the strategist
        if account.address != self.strategist_address:
            raise ValueError(
                f"Signer {account.address} is not the vault strategist {self.strategist_address}. Cannot submit order."
            )

        progress_step("Comparing to onchain intent")
        tokens, weights = _call_view(self.contract.functions.getIntent())
        onchain = {
            checksum_address(token): int(weight)
            for token, weight in zip(tokens, weights, strict=True)
        }
        proposed = {
            checksum_address(token): int(value) for token, value in order_intent.items()
        }
        if onchain == proposed:
            print_warn("Onchain intent already matches; skipping submit.")
            return None

        nonce = self.w3.eth.get_transaction_count(account.address, "pending")

        items = [
            {"token": checksum_address(token), "weight": value}
            for token, value in order_intent.items()
        ]

        progress_step("Estimating gas for submitIntent")
        gas_estimate = self.contract.functions.submitIntent(items).estimate_gas(
            {"from": account.address, "nonce": nonce}
        )
        gas_limit = gas_limit_with_buffer(gas_estimate)

        tx = build_tx(
            self.w3,
            self.contract.functions.submitIntent(items),
            {
                "from": account.address,
                "nonce": nonce,
                "gas": gas_limit,
            },
        )

        signed = account.sign_transaction(tx)
        progress_step("Broadcasting submitIntent transaction")
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        tx_hash_hex = tx_hash.hex()

        progress_step("Waiting for confirmation")
        receipt = self._wait_for_transaction_receipt(tx_hash_hex)

        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )

        decoded_logs = self._decode_logs(receipt)

        return TransactionResult(
            tx_hash=tx_hash_hex, receipt=receipt, decoded_logs=decoded_logs
        )


class OrionEncryptedVault(OrionVault):
    """OrionEncryptedVault contract (confidential HPKE intents/portfolios)."""

    def __init__(self, contract_address: str | None = None):
        """Initialize the OrionEncryptedVault contract.

        Args:
            contract_address: Vault address. If omitted, uses ``ORION_VAULT_ADDRESS``.
        """
        super().__init__("OrionEncryptedVault", contract_address=contract_address)

    def get_portfolio(self, block: int | None = None) -> bytes:
        """Fetch the opaque portfolio OrionCiphertext blob.

        Args:
            block: Optional block number for a historical ``eth_call``.
        """
        return _call_view(
            self.contract.functions.getPortfolio(), block_identifier=block
        )

    def get_intent(self) -> bytes:
        """Fetch the opaque intent OrionCiphertext blob."""
        return _call_view(self.contract.functions.getIntent())

    def submit_order_intent(
        self,
        order_intent: dict[str, int],
    ) -> TransactionResult:
        """Encrypt then submit a portfolio order intent.

        Seals the plaintext weights with Orion HPKE (``Intent.encrypt()``, using
        ``OrionConfig.hpkePublicKey()``) and submits the resulting ciphertext.

        Args:
            order_intent: Dictionary mapping token addresses to scaled weights.

        Returns:
            TransactionResult
        """
        from .intent import Intent

        require_system_idle("submit order intent")

        config = OrionConfig()
        strategist_private_key = validate_var(
            os.getenv("STRATEGIST_PRIVATE_KEY"),
            error_message=(
                "STRATEGIST_PRIVATE_KEY environment variable is missing or invalid. "
                "Please set STRATEGIST_PRIVATE_KEY in your .env file or as an environment variable. "
                "Follow the SDK Installation instructions to get one: https://sdk.orionfinance.ai/"
            ),
        )

        account = self.w3.eth.account.from_key(strategist_private_key)
        progress_step("Verifying strategist signer")
        if account.address != self.strategist_address:
            raise ValueError(
                f"Signer {account.address} is not the vault strategist "
                f"{self.strategist_address}. Cannot submit order."
            )

        progress_step("Fetching HPKE public key from OrionConfig")
        hpke_key = config.hpke_public_key
        ciphertext = Intent(order_intent).encrypt(hpke_key)

        nonce = self.w3.eth.get_transaction_count(account.address, "pending")

        progress_step("Estimating gas for submitIntent")
        gas_estimate = self.contract.functions.submitIntent(ciphertext).estimate_gas(
            {"from": account.address, "nonce": nonce}
        )
        gas_limit = gas_limit_with_buffer(gas_estimate)

        tx = build_tx(
            self.w3,
            self.contract.functions.submitIntent(ciphertext),
            {
                "from": account.address,
                "nonce": nonce,
                "gas": gas_limit,
            },
        )

        signed = account.sign_transaction(tx)
        progress_step("Broadcasting submitIntent transaction")
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        tx_hash_hex = tx_hash.hex()

        progress_step("Waiting for confirmation")
        receipt = self._wait_for_transaction_receipt(tx_hash_hex)

        if receipt["status"] != 1:
            raise TransactionFailedError(
                f"Transaction failed with status: {receipt['status']}"
            )

        decoded_logs = self._decode_logs(receipt)

        return TransactionResult(
            tx_hash=tx_hash_hex, receipt=receipt, decoded_logs=decoded_logs
        )
