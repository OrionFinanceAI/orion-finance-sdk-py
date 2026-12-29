"""Tests for public RPC defaults and probing."""

from unittest.mock import MagicMock, patch

import pytest
from orion_finance_sdk_py.rpc import (
    DEFAULT_PUBLIC_MAINNET_RPC_URLS,
    DEFAULT_PUBLIC_RPC_URLS,
    block_at_timestamp,
    build_tx,
    call_with_rpc_retry,
    clear_default_rpc_cache,
    gas_limit_with_buffer,
    pick_default_mainnet_rpc,
    pick_default_rpc,
    rpc_works,
    tx_fee_params,
)


def setup_function():
    clear_default_rpc_cache()


def teardown_function():
    clear_default_rpc_cache()


def test_default_public_rpc_urls_match_install_order():
    assert DEFAULT_PUBLIC_RPC_URLS == (
        "https://1rpc.io/sepolia",
        "https://0xrpc.io/sep",
        "https://ethereum-sepolia-rpc.publicnode.com",
        "https://evm.stupidtech.net/v1/11155111",
    )


def test_rpc_works_true_when_connected():
    with patch("web3.Web3") as MockWeb3:
        instance = MagicMock()
        instance.is_connected.return_value = True
        MockWeb3.return_value = instance
        assert rpc_works("https://example.invalid") is True


def test_rpc_works_false_on_error():
    with patch("web3.Web3", side_effect=RuntimeError("boom")):
        assert rpc_works("https://example.invalid") is False


def test_pick_default_rpc_tries_in_order_and_caches():
    calls: list[str] = []

    def _works(url, timeout=5.0):
        calls.append(url)
        return url == DEFAULT_PUBLIC_RPC_URLS[1]

    with patch("orion_finance_sdk_py.rpc.rpc_works", side_effect=_works):
        assert pick_default_rpc() == DEFAULT_PUBLIC_RPC_URLS[1]
        # Second call uses cache - no more probes
        assert pick_default_rpc() == DEFAULT_PUBLIC_RPC_URLS[1]

    assert calls == [DEFAULT_PUBLIC_RPC_URLS[0], DEFAULT_PUBLIC_RPC_URLS[1]]


def test_pick_default_rpc_returns_none_when_all_fail():
    with patch("orion_finance_sdk_py.rpc.rpc_works", return_value=False):
        assert pick_default_rpc() is None


def test_default_public_mainnet_rpc_urls_order():
    assert DEFAULT_PUBLIC_MAINNET_RPC_URLS == (
        "https://ethereum-rpc.publicnode.com",
        "https://eth-mainnet.g.alchemy.com/public",
        "https://public.1rpc.io/eth",
        "https://eth.drpc.org/",
    )


def test_pick_default_mainnet_rpc_tries_in_order_and_caches():
    calls: list[str] = []

    def _works(url, timeout=5.0):
        calls.append(url)
        return url == DEFAULT_PUBLIC_MAINNET_RPC_URLS[1]

    with patch("orion_finance_sdk_py.rpc.rpc_works", side_effect=_works):
        assert pick_default_mainnet_rpc() == DEFAULT_PUBLIC_MAINNET_RPC_URLS[1]
        assert pick_default_mainnet_rpc() == DEFAULT_PUBLIC_MAINNET_RPC_URLS[1]

    assert calls == [
        DEFAULT_PUBLIC_MAINNET_RPC_URLS[0],
        DEFAULT_PUBLIC_MAINNET_RPC_URLS[1],
    ]


def test_pick_default_mainnet_rpc_returns_none_when_all_fail():
    with patch("orion_finance_sdk_py.rpc.rpc_works", return_value=False):
        assert pick_default_mainnet_rpc() is None


def test_clear_default_rpc_cache_resets_mainnet_cache():
    with patch(
        "orion_finance_sdk_py.rpc.rpc_works",
        return_value=True,
    ):
        assert pick_default_mainnet_rpc() == DEFAULT_PUBLIC_MAINNET_RPC_URLS[0]
    clear_default_rpc_cache()
    calls: list[str] = []

    def _works(url, timeout=5.0):
        calls.append(url)
        return True

    with patch("orion_finance_sdk_py.rpc.rpc_works", side_effect=_works):
        assert pick_default_mainnet_rpc() == DEFAULT_PUBLIC_MAINNET_RPC_URLS[0]
    assert calls == [DEFAULT_PUBLIC_MAINNET_RPC_URLS[0]]


def test_call_with_rpc_retry_succeeds_after_connection_error():
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 2:
            raise ConnectionError("reset by peer")
        return "ok"

    with patch("orion_finance_sdk_py.rpc.time.sleep") as sleep:
        assert call_with_rpc_retry(flaky, retries=3, backoff_factor=0.01) == "ok"
        sleep.assert_called_once()
    assert calls["n"] == 2


def test_call_with_rpc_retry_exhausts_and_reraises():
    with patch("orion_finance_sdk_py.rpc.time.sleep"):
        with pytest.raises(ConnectionError, match="still down"):
            call_with_rpc_retry(
                lambda: (_ for _ in ()).throw(ConnectionError("still down")),
                retries=3,
                backoff_factor=0.01,
            )


def test_call_with_rpc_retry_does_not_retry_value_error():
    calls = {"n": 0}

    def boom():
        calls["n"] += 1
        raise ValueError("bad input")

    with pytest.raises(ValueError, match="bad input"):
        call_with_rpc_retry(boom, retries=5, backoff_factor=0.01)
    assert calls["n"] == 1


def test_block_at_timestamp_respects_bounds():
    w3 = MagicMock()
    timestamps = {10: 1000, 11: 1100, 12: 1200, 13: 1300, 14: 1400}
    w3.eth.get_block.side_effect = lambda n: {"timestamp": timestamps[int(n)]}

    assert block_at_timestamp(w3, 1250, lo=10, hi=14) == 12
    # Does not fetch genesis or tip outside the window
    fetched = {int(c.args[0]) for c in w3.eth.get_block.call_args_list}
    assert 0 not in fetched
    assert fetched <= set(timestamps)


def test_block_at_timestamp_rejects_negative():
    w3 = MagicMock()
    with pytest.raises(ValueError, match="non-negative"):
        block_at_timestamp(w3, -1)


def test_tx_fee_params_matches_ethers_eip1559_heuristic():
    """sdk-ts / ethers: maxFeePerGas = 2 * baseFee + maxPriorityFeePerGas."""
    w3 = MagicMock()
    w3.eth.get_block.return_value = {"baseFeePerGas": 10, "timestamp": 1}
    w3.eth.max_priority_fee = 3
    assert tx_fee_params(w3) == {
        "type": 2,
        "maxPriorityFeePerGas": 3,
        "maxFeePerGas": 23,
    }


def test_tx_fee_params_falls_back_to_one_gwei_priority():
    w3 = MagicMock()
    w3.eth.get_block.return_value = {"baseFeePerGas": 10, "timestamp": 1}

    class _BadPriority:
        def __int__(self) -> int:
            raise RuntimeError("no priority fee")

    w3.eth.max_priority_fee = _BadPriority()
    assert tx_fee_params(w3) == {
        "type": 2,
        "maxPriorityFeePerGas": 1_000_000_000,
        "maxFeePerGas": 1_000_000_020,
    }


def test_tx_fee_params_legacy_gas_price_without_base_fee():
    w3 = MagicMock()
    w3.eth.get_block.return_value = {"timestamp": 1}
    w3.eth.gas_price = 42
    assert tx_fee_params(w3) == {"gasPrice": 42}


@pytest.mark.parametrize("strategy_price", [7_000_000_000, hex(7_000_000_000)])
def test_build_tx_with_gas_price_strategy_signs(strategy_price):
    """A configured web3 strategy sees the real tx and yields a legacy transaction."""
    from web3 import Web3
    from web3.providers import BaseProvider

    class _Provider(BaseProvider):
        def make_request(self, method, params):
            if method == "eth_chainId":
                result = hex(1)
            elif method == "eth_getBlockByNumber":
                result = {"number": "0x1", "baseFeePerGas": hex(10)}
            elif method == "eth_maxPriorityFeePerGas":
                result = hex(3)
            else:
                raise AssertionError(f"unexpected RPC call {method}")
            return {"jsonrpc": "2.0", "id": 1, "result": result}

    w3 = Web3(_Provider())
    account = w3.eth.account.create()

    def strategy(_w3, tx):
        assert tx["from"] == account.address
        assert tx["to"] == "0x" + "11" * 20
        assert tx["data"]
        return strategy_price

    w3.eth.set_gas_price_strategy(strategy)
    contract = w3.eth.contract(
        address="0x" + "11" * 20,
        abi=[
            {
                "type": "function",
                "name": "ping",
                "stateMutability": "nonpayable",
                "inputs": [],
                "outputs": [],
            }
        ],
    )

    tx = build_tx(
        w3,
        contract.functions.ping(),
        {"from": account.address, "nonce": 0, "gas": 50_000},
    )

    assert tx["gasPrice"] == 7_000_000_000
    assert "maxFeePerGas" not in tx
    assert "maxPriorityFeePerGas" not in tx
    account.sign_transaction(tx)


def test_gas_limit_with_buffer_ceils_twenty_percent():
    assert gas_limit_with_buffer(100) == 120
    assert gas_limit_with_buffer(1) == 2
