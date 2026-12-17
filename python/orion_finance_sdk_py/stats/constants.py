"""Calendar and ranking constants for the stats pack."""

DEFAULT_PERIODS_PER_YEAR = 365
TRACK_RECORD_FULL_TRUST_WEEKS = 26
BPS_PER_UNIT = 10_000
ZERO_VARIANCE = 1e-10
# Spacing below this is a sub-daily stub, not a daily return. 20h leaves room
# for block-time jitter and 23h DST days on local-time indices.
MIN_DAILY_SPACING_SECONDS = 20 * 3600
