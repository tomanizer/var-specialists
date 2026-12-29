import unittest

from core import var_specialist_agent as var
from core.var_specialist_agent import AssetClass, route_query


class RoutingTests(unittest.TestCase):
    def assert_routes(self, expected: AssetClass, *questions: str) -> None:
        for question in questions:
            with self.subTest(question=question):
                self.assertEqual(route_query(question), expected)

    def test_documented_examples(self) -> None:
        self.assert_routes(AssetClass.RATES, "key rate DV01 for a swap book")
        self.assert_routes(AssetClass.COMMODITIES, "crack spread VaR")
        self.assert_routes(AssetClass.CREDIT, "CDS index tranche")

    def test_product_phrases_disambiguate_swaps(self) -> None:
        self.assert_routes(AssetClass.RATES, "How do I stress a swap book?")
        self.assert_routes(AssetClass.FX, "How do I stress FX swaps?")
        self.assert_routes(AssetClass.EQUITIES, "What drives variance swap VaR?")
        self.assert_routes(AssetClass.CREDIT, "Reprice a credit default swap")

    def test_ordinary_words_are_not_short_product_codes(self) -> None:
        self.assert_routes(
            AssetClass.COMMODITIES,
            "How do I capture Samuelson effect in gas VaR?",
            "How do I model Samuelson effect in gas VaR?",
            "Do absolute changes work for oil?",
        )
        self.assert_routes(AssetClass.EQUITIES, "How do I capture small cap equity risk?")
        self.assert_routes(AssetClass.RATES, "Should I use absolute returns for negative rates?")
        self.assert_routes(
            AssetClass.CROSS_ASSET,
            "How should I backtest expected shortfall?",
            "Should I use absolute changes?",
            "How do I capture tail risk?",
            "How should I align market closes?",
        )

    def test_desk_terms_and_inflections(self) -> None:
        self.assert_routes(AssetClass.RATES, "Reconcile KR01 buckets", "Stress swaptions")
        self.assert_routes(AssetClass.CREDIT, "How do CLOs behave?", "Stress ABS spreads")
        self.assert_routes(AssetClass.EQUITIES, "How do dividends affect VaR?")
        self.assert_routes(AssetClass.COMMODITIES, "Test the front two WTI futures")
        self.assert_routes(
            AssetClass.FX, "Reprice NDFs", "Stress EURUSD barriers", "Stress EUR/USD barriers"
        )

    def test_portfolio_intent_survives_named_desks(self) -> None:
        self.assert_routes(
            AssetClass.CROSS_ASSET,
            "Capital allocation across desks",
            "How do I aggregate VaR across my rates and credit desks?",
            "What can go wrong when aggregating FX and equity VaR?",
            "How should I model equity and credit risk jointly?",
            "Each desk sorts its own history. Can I add losses by rank?",
            "Do two desk VaRs imply a joint VaR?",
        )

    def test_hedging_and_simple_sums_do_not_change_a_known_desk(self) -> None:
        self.assert_routes(
            AssetClass.RATES, "A delta-hedged swaption book", "Aggregate KR01 across tenors"
        )
        self.assert_routes(AssetClass.FX, "Delta hedging FX options")
        self.assert_routes(AssetClass.EQUITIES, "Aggregating single stock exposures")
        self.assertEqual(var.explain_route("What about delta hedging?").reason, "no match")
        for text in ("Each desk sorts its losses", "Two desk VaRs", "Two desks"):
            with self.subTest(text=text):
                self.assertEqual(var.explain_route(text).reason, "portfolio")

    def test_no_match_and_tie_are_observable_fallbacks(self) -> None:
        for question, reason in (("How many observations?", "no match"), ("FX or equity?", "tie")):
            with self.subTest(question=question):
                suggestion = var.explain_route(question)
                self.assertEqual(suggestion.reason, reason)
                self.assertEqual(suggestion.asset_class, AssetClass.CROSS_ASSET)

    def test_longest_phrases_do_not_also_vote_for_generic_words(self) -> None:
        suggestion = var.explain_route("Can we capture the variance-swap exposure?")
        self.assertEqual(suggestion.asset_class, AssetClass.EQUITIES)
        self.assertEqual(suggestion.matches, ("variance swap",))

    def test_verbs_should_not_change_the_route(self) -> None:
        for desk, keywords in var.ROUTING_KEYWORDS:
            for term in keywords:
                with self.subTest(term=term):
                    self.assertEqual(route_query(f"How do I model {term} risk?"), desk)
                    self.assertEqual(route_query(f"How do I capture {term} risk?"), desk)

    def test_risk_codes_and_curve_products(self) -> None:
        self.assert_routes(AssetClass.RATES, "Cross-currency basis risk", "SOFR caps and floors")
        self.assert_routes(AssetClass.FX, "USD/JPY options", "USDJPY options")
        self.assert_routes(AssetClass.CREDIT, "CDS index VaR", "credit-default swaps")
        self.assert_routes(AssetClass.COMMODITIES, "Commodity swaps", "crack-spread VaR")
        self.assert_routes(AssetClass.EQUITIES, "How do I model large-cap stocks?")
