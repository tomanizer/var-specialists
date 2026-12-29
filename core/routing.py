"""Deterministic desk suggestions. Route only the first question of a session."""

import re
from collections import Counter
from dataclasses import dataclass
from enum import StrEnum


class AssetClass(StrEnum):
    RATES = "rates"
    EQUITIES = "equities"
    FX = "fx"
    COMMODITIES = "commodities"
    CREDIT = "credit"
    CROSS_ASSET = "cross_asset"
    AUTO = "auto"


# Punctuation is normalised to spaces. Product phrases win over their components.
_AGGREGATION = ("aggregate", "aggregating", "aggregation", "aggregated")
# fmt: off
ROUTING_KEYWORDS = (
    (AssetClass.RATES, (
        "interest rate", "yield curve", "swap", "swaption", "dv01", "pv01", "kr01",
        "key rate", "duration", "convexity", "rates", "bond var", "girr", "libor",
        "sofr", "ois", "xccy", "cross currency", "cap", "floor", "fra", "euribor",
        "gilt", "treasury curve",
    )),
    (AssetClass.CREDIT, (
        "credit", "cds", "cds index", "cdx", "itraxx", "tranche", "default risk",
        "credit spread", "credit default swap", "cs01", "jump to default", "jtd",
        "clo", "abs", "recovery rate", "base correlation", "drc", "fallen angel",
        "high yield", "investment grade", "csr", "migration", "default probability",
    )),
    (AssetClass.COMMODITIES, (
        "commodity", "commodities", "commodity swap", "wti", "brent", "crude", "oil",
        "natural gas", "power", "energy var", "crack spread", "spark spread", "metal",
        "gold", "copper", "agricultural", "contango", "backwardation", "samuelson",
        "emission", "carbon",
    )),
    (AssetClass.FX, (
        "fx", "foreign exchange", "currency", "forex", "ndf", "fx option", "fx forward",
        "fx swap", "currency swap", "eur usd", "usd jpy", "gbp usd", "eurusd", "usdjpy",
        "gbpusd", "em currency", "peg", "devaluation", "risk reversal fx", "fx vol",
    )),
    (AssetClass.EQUITIES, (
        "equity", "equities", "stock", "index var", "vix", "equity option", "equity swap",
        "variance swap", "volatility swap", "dispersion", "beta", "single stock",
        "equity vol", "dividend", "small cap", "large cap", "skew equity", "gamma equity",
        "stock option", "equity index", "equity derivative",
    )),
    (AssetClass.CROSS_ASSET, (
        "cross asset", *_AGGREGATION, "each desk", "two desk", "multiple desk",
        "diversification", "firm wide", "firmwide", "portfolio level", "total var",
        "component var", "capital allocation", "euler", "multi asset", "across desks",
    )),
)
# fmt: on

_TERMS = {term: desk for desk, words in ROUTING_KEYWORDS for term in words}
_PATTERN = re.compile(
    r"\b(" + "|".join(map(re.escape, sorted(_TERMS, key=len, reverse=True))) + r")s?\b"
)


@dataclass(frozen=True)
class Route:
    asset_class: AssetClass
    matches: tuple[str, ...]
    reason: str


def explain_route(query: str) -> Route:
    """Report unique non-overlapping terms, including explicit portfolio intent."""
    words = re.sub(r"[\W_]+", " ", query.casefold())
    matched = tuple(dict.fromkeys(_PATTERN.findall(words)))
    scores = Counter(_TERMS[term] for term in matched)
    if not scores:
        return Route(AssetClass.CROSS_ASSET, (), "no match")
    # Summing one desk's positions or curve buckets still belongs to that desk.
    if len(scores) == 2 and AssetClass.CROSS_ASSET in scores:
        portfolio_terms = [t for t in matched if _TERMS[t] == AssetClass.CROSS_ASSET]
        if all(t in _AGGREGATION for t in portfolio_terms):
            del scores[AssetClass.CROSS_ASSET]
    if AssetClass.CROSS_ASSET in scores or (
        len(scores) > 1 and re.search(r"\b(joint|jointly|across|combined|together)\b", words)
    ):
        return Route(AssetClass.CROSS_ASSET, matched, "portfolio")
    best = scores.most_common(2)
    if len(best) > 1 and best[0][1] == best[1][1]:
        return Route(AssetClass.CROSS_ASSET, matched, "tie")
    return Route(best[0][0], matched, "keywords")


def route_query(query: str) -> AssetClass:
    return explain_route(query).asset_class
