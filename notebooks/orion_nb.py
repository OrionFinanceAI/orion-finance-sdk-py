"""Shared setup for the Orion notebooks: mainnet guard, daily sampling and styling.

Every notebook reads the production (Ethereum mainnet) deployment. ``connect``
overrides any ``CHAIN`` / ``CHAIN_ID`` in the environment so that a Sepolia
``.env`` cannot leak testnet data into the results.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

import matplotlib.pyplot as plt
import pandas as pd
from cycler import cycler
from dotenv import find_dotenv, load_dotenv
from IPython.display import Markdown, display
from orion_finance_sdk_py import (
    OrionConfig,
    OrionEncryptedVault,
    OrionTransparentVault,
)
from orion_finance_sdk_py.orion_config_env import MAINNET_CHAIN_ID
from web3.exceptions import BadFunctionCallOutput, ContractLogicError

BLUE = "#0D3AA9"
NAVY = "#051743"
MUTED = "#5c5c63"
GRID = "#e4e4e8"
# Categorical order chosen for colour-vision-deficiency separation.
PALETTE = [
    "#257de0",
    "#f47230",
    "#00b894",
    "#f2a600",
    "#ee7fac",
    "#008a17",
    "#6a4ce2",
    "#ec4647",
]

# Before the first production vault; earlier samples are simply empty.
PROTOCOL_START = datetime(2026, 9, 1, tzinfo=timezone.utc)

_BLOCKS_PER_DAY = 7200  # 12-second slots: a day never holds more blocks


def connect() -> OrionConfig:
    """Return ``OrionConfig`` for Ethereum mainnet, or raise."""
    load_dotenv(find_dotenv(usecwd=True))
    os.environ["CHAIN"] = "mainnet"
    os.environ["CHAIN_ID"] = str(MAINNET_CHAIN_ID)
    config = OrionConfig()
    if int(config.chain_id) != MAINNET_CHAIN_ID:
        raise RuntimeError(
            f"Expected Ethereum mainnet, got chain id {config.chain_id}. "
            "Check MAINNET_RPC_URL."
        )
    return config


def apply_style() -> None:
    """Apply the shared chart style."""
    plt.rcParams.update(
        {
            "axes.prop_cycle": cycler(color=PALETTE),
            "axes.edgecolor": GRID,
            "axes.labelcolor": MUTED,
            "axes.titlecolor": NAVY,
            "axes.titlelocation": "left",
            "axes.titleweight": "bold",
            "axes.titlesize": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 0.7,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "lines.linewidth": 2,
            "legend.frameon": False,
            "figure.dpi": 110,
            "savefig.dpi": 160,
        }
    )


def daily_blocks(
    config: OrionConfig, start: datetime = PROTOCOL_START
) -> list[tuple[pd.Timestamp, int]]:
    """``(00:00 UTC, block)`` pairs from ``start`` to today.

    One grid is shared by every series in a notebook, so rows line up across
    vaults and assets and a rerun on the same day reads the same blocks.
    """
    day = start.replace(hour=0, minute=0, second=0, microsecond=0)
    now = datetime.now(timezone.utc)
    tip = int(config.w3.eth.block_number)
    block = config.block_at_timestamp(int(day.timestamp()))
    grid = [(pd.Timestamp(day), block)]
    while (day := day + timedelta(days=1)) <= now:
        block = config.block_at_timestamp(
            int(day.timestamp()), lo=block, hi=min(block + _BLOCKS_PER_DAY, tip)
        )
        grid.append((pd.Timestamp(day), block))
    return grid


def load_vaults(config: OrionConfig) -> list[tuple[str, object]]:
    """``(privacy, vault)`` for every vault registered on the protocol."""
    return [
        ("Transparent", OrionTransparentVault(contract_address=a))
        for a in config.orion_transparent_vaults
    ] + [
        ("Encrypted", OrionEncryptedVault(contract_address=a))
        for a in config.orion_encrypted_vaults
    ]


def vault_panels(
    config: OrionConfig,
    vaults: list[tuple[str, object]],
    grid: list[tuple[pd.Timestamp, int]],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Daily share price and TVL, both in underlying units, one column per vault.

    A day is left empty when the vault was not deployed or held no assets, so an
    unfunded vault's flat 1.0 share price never counts as track record.
    """
    scale = 10 ** config.token_decimals(config.underlying_asset)
    prices, tvls = {}, {}
    for _, vault in vaults:
        price, tvl = {}, {}
        for day, block in grid:
            try:
                assets = vault.total_assets_at(block)
                if assets <= 0:
                    continue
                price[day] = vault.share_price_at(block) / scale
                tvl[day] = assets / scale
            except (BadFunctionCallOutput, ContractLogicError, ValueError):
                continue  # not deployed yet at this block
        prices[vault.name] = pd.Series(price, dtype=float)
        tvls[vault.name] = pd.Series(tvl, dtype=float)
    index = pd.DatetimeIndex([day for day, _ in grid])
    return (
        pd.DataFrame(prices).reindex(index),
        pd.DataFrame(tvls).reindex(index),
    )


def asset_prices(
    config: OrionConfig,
    registry,
    grid: list[tuple[pd.Timestamp, int]],
) -> pd.DataFrame:
    """Daily oracle price of every whitelisted asset, labelled by name."""
    assets = list(config.whitelisted_assets)
    names = dict(zip(assets, config.whitelisted_asset_names, strict=True))
    scale = 10**registry.price_adapter_decimals
    rows = {
        day: {
            names[address]: price / scale
            for address, price in registry.get_prices(
                block=block, assets=assets, skip_unavailable=True
            ).items()
        }
        for day, block in grid
    }
    return pd.DataFrame.from_dict(rows, orient="index").dropna(axis=0, how="all")


def table(frame: pd.DataFrame, formats: dict | None = None) -> None:
    """Display a frame as a clean table, with missing values shown as a dash."""
    display(
        frame.style.format(formats or {}, na_rep="–").set_table_styles(
            [
                {"selector": "th", "props": [("text-align", "left")]},
                {"selector": "td", "props": [("text-align", "right")]},
            ]
        )
    )


def note(text: str) -> None:
    """Display generated Markdown, so commentary always matches the data."""
    display(Markdown(text))
