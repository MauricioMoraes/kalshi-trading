"""
Tax tracking for Kalshi trading.

Implements FIFO accounting and generates tax reports.
Accounts for 2026 "One Big Beautiful Bill Act" implications.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import json


logger = logging.getLogger(__name__)


@dataclass
class TaxLot:
    """A tax lot (purchase) using FIFO accounting."""
    lot_id: str
    ticker: str
    side: str
    quantity: int
    cost_basis: float  # Total cost
    open_date: datetime
    close_date: Optional[datetime] = None
    remaining_quantity: int = None

    def __post_init__(self):
        if self.remaining_quantity is None:
            self.remaining_quantity = self.quantity

    @property
    def cost_per_contract(self) -> float:
        """Cost per contract."""
        return self.cost_basis / self.quantity if self.quantity > 0 else 0.0


@dataclass
class RealizedGain:
    """A realized gain/loss from closing a position."""
    ticker: str
    side: str
    quantity: int
    cost_basis: float
    proceeds: float
    open_date: datetime
    close_date: datetime

    @property
    def gain(self) -> float:
        """Gain (positive) or loss (negative)."""
        return self.proceeds - self.cost_basis

    @property
    def holding_period_days(self) -> int:
        """Holding period in days."""
        return (self.close_date - self.open_date).days

    @property
    def is_long_term(self) -> bool:
        """Check if long-term (>365 days)."""
        return self.holding_period_days > 365


class TaxTracker:
    """
    Track all trades for tax reporting using FIFO accounting.

    Handles:
    - FIFO lot tracking
    - Short-term vs long-term gains
    - Tax report generation
    - 2026 "One Big Beautiful Bill Act" scenario modeling
    """

    def __init__(self):
        """Initialize tax tracker."""
        self.tax_lots: List[TaxLot] = []
        self.realized_gains: List[RealizedGain] = []

        logger.info("Initialized tax tracker (FIFO accounting)")

    def open_lot(
        self,
        lot_id: str,
        ticker: str,
        side: str,
        quantity: int,
        cost_basis: float
    ):
        """
        Record opening a tax lot.

        Args:
            lot_id: Unique lot identifier
            ticker: Market ticker
            side: "yes" or "no"
            quantity: Number of contracts
            cost_basis: Total cost (including fees/slippage)
        """
        lot = TaxLot(
            lot_id=lot_id,
            ticker=ticker,
            side=side,
            quantity=quantity,
            cost_basis=cost_basis,
            open_date=datetime.now()
        )

        self.tax_lots.append(lot)

        logger.debug(f"Opened tax lot: {ticker} {quantity}x {side} cost=${cost_basis:.2f}")

    def close_lots(
        self,
        ticker: str,
        side: str,
        quantity: int,
        proceeds: float
    ):
        """
        Close lots using FIFO accounting.

        Args:
            ticker: Market ticker
            side: "yes" or "no"
            quantity: Number of contracts sold
            proceeds: Total proceeds (after fees/slippage)
        """
        remaining_to_close = quantity
        close_date = datetime.now()

        # FIFO: Close oldest lots first
        for lot in self.tax_lots:
            if remaining_to_close <= 0:
                break

            # Match ticker and side, and lot must be open
            if lot.ticker == ticker and lot.side == side and lot.remaining_quantity > 0:
                # Close as much as possible from this lot
                close_qty = min(lot.remaining_quantity, remaining_to_close)

                # Calculate proportional cost and proceeds
                proportion = close_qty / quantity
                lot_cost = (close_qty / lot.quantity) * lot.cost_basis
                lot_proceeds = proceeds * proportion

                # Create realized gain record
                gain = RealizedGain(
                    ticker=ticker,
                    side=side,
                    quantity=close_qty,
                    cost_basis=lot_cost,
                    proceeds=lot_proceeds,
                    open_date=lot.open_date,
                    close_date=close_date
                )

                self.realized_gains.append(gain)

                # Update lot
                lot.remaining_quantity -= close_qty
                if lot.remaining_quantity == 0:
                    lot.close_date = close_date

                remaining_to_close -= close_qty

                logger.debug(
                    f"Closed tax lot: {ticker} {close_qty}x {side} "
                    f"gain=${gain.gain:.2f} "
                    f"holding_period={gain.holding_period_days}d"
                )

        if remaining_to_close > 0:
            logger.warning(
                f"Could not close {remaining_to_close} contracts "
                f"(insufficient lots for {ticker} {side})"
            )

    def get_tax_summary(self, year: int) -> dict:
        """
        Generate tax summary for a year.

        Args:
            year: Tax year

        Returns:
            Dict with tax summary
        """
        year_gains = [
            g for g in self.realized_gains
            if g.close_date.year == year
        ]

        short_term_gains = [g for g in year_gains if not g.is_long_term]
        long_term_gains = [g for g in year_gains if g.is_long_term]

        # Calculate totals
        short_term_gain = sum(g.gain for g in short_term_gains if g.gain > 0)
        short_term_loss = abs(sum(g.gain for g in short_term_gains if g.gain < 0))
        long_term_gain = sum(g.gain for g in long_term_gains if g.gain > 0)
        long_term_loss = abs(sum(g.gain for g in long_term_gains if g.gain < 0))

        # Calculate net
        net_short_term = short_term_gain - short_term_loss
        net_long_term = long_term_gain - long_term_loss
        net_total = net_short_term + net_long_term

        return {
            "year": year,
            "total_trades": len(year_gains),

            # Short-term
            "short_term_trades": len(short_term_gains),
            "short_term_gains": short_term_gain,
            "short_term_losses": short_term_loss,
            "net_short_term": net_short_term,

            # Long-term
            "long_term_trades": len(long_term_gains),
            "long_term_gains": long_term_gain,
            "long_term_losses": long_term_loss,
            "net_long_term": net_long_term,

            # Total
            "total_gains": short_term_gain + long_term_gain,
            "total_losses": short_term_loss + long_term_loss,
            "net_total": net_total
        }

    def calculate_2026_gambling_tax_impact(self, year: int) -> dict:
        """
        Calculate tax impact under 2026 "One Big Beautiful Bill Act".

        The law caps gambling loss deductions at 90% of gains.

        Args:
            year: Tax year

        Returns:
            Dict comparing scenarios
        """
        summary = self.get_tax_summary(year)

        total_gains = summary["total_gains"]
        total_losses = summary["total_losses"]

        # Scenario 1: Financial derivative treatment (current)
        # Full loss deductions allowed
        scenario_financial = {
            "treatment": "Financial Derivative",
            "taxable_income": summary["net_total"],
            "description": "Full loss deductions (CFTC-regulated derivative)"
        }

        # Scenario 2: Gambling treatment under 2026 law
        # Can only deduct 90% of losses
        deductible_losses = min(total_losses, total_gains * 0.90)
        non_deductible_losses = total_losses - deductible_losses
        taxable_income_gambling = total_gains - deductible_losses

        scenario_gambling = {
            "treatment": "Gambling (2026 law)",
            "total_gains": total_gains,
            "total_losses": total_losses,
            "deductible_losses": deductible_losses,
            "non_deductible_losses": non_deductible_losses,
            "taxable_income": taxable_income_gambling,
            "description": "90% loss cap (if Kalshi treated as gambling)"
        }

        # Calculate difference
        tax_difference = taxable_income_gambling - scenario_financial["taxable_income"]

        return {
            "year": year,
            "scenario_financial_derivative": scenario_financial,
            "scenario_gambling_2026": scenario_gambling,
            "additional_taxable_income_if_gambling": tax_difference,
            "warning": "Consult tax professional - Kalshi's classification unclear"
        }

    def export_tax_report(self, year: int, filepath: str):
        """
        Export detailed tax report to JSON.

        Args:
            year: Tax year
            filepath: Output file path
        """
        year_gains = [
            g for g in self.realized_gains
            if g.close_date.year == year
        ]

        report = {
            "year": year,
            "summary": self.get_tax_summary(year),
            "gambling_scenario": self.calculate_2026_gambling_tax_impact(year),
            "trades": [
                {
                    "ticker": g.ticker,
                    "side": g.side,
                    "quantity": g.quantity,
                    "cost_basis": g.cost_basis,
                    "proceeds": g.proceeds,
                    "gain": g.gain,
                    "open_date": g.open_date.isoformat(),
                    "close_date": g.close_date.isoformat(),
                    "holding_period_days": g.holding_period_days,
                    "term": "long" if g.is_long_term else "short"
                }
                for g in year_gains
            ]
        }

        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)

        logger.info(f"Exported tax report to {filepath}")

    def __repr__(self) -> str:
        total_lots = len(self.tax_lots)
        open_lots = len([l for l in self.tax_lots if l.remaining_quantity > 0])
        return f"TaxTracker(lots={total_lots}, open={open_lots}, gains={len(self.realized_gains)})"
