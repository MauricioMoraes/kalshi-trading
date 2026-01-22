"""
Fee calculator for Kalshi trading.

Tracks all fees: trading, withdrawals, deposits.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import List


logger = logging.getLogger(__name__)


@dataclass
class FeeRecord:
    """Record of a fee."""
    fee_type: str  # "trading", "withdrawal", "deposit"
    amount: float
    description: str
    timestamp: datetime


class FeeCalculator:
    """
    Calculate and track all Kalshi fees.

    Note: As of 2026, trading fees are 0% promotional.
    """

    def __init__(
        self,
        maker_fee_per_contract: float = 0.00,  # 2026 promotional
        taker_fee_per_contract: float = 0.00,  # 2026 promotional
        withdrawal_fee: float = 2.00,
        debit_card_fee_pct: float = 0.029,
        debit_card_fee_fixed: float = 0.30
    ):
        """
        Initialize fee calculator.

        Args:
            maker_fee_per_contract: Fee for maker orders (currently $0)
            taker_fee_per_contract: Fee for taker orders (currently $0)
            withdrawal_fee: Flat withdrawal fee ($2)
            debit_card_fee_pct: Debit card fee percentage (2.9%)
            debit_card_fee_fixed: Debit card fixed fee ($0.30)
        """
        self.maker_fee = maker_fee_per_contract
        self.taker_fee = taker_fee_per_contract
        self.withdrawal_fee = withdrawal_fee
        self.debit_card_fee_pct = debit_card_fee_pct
        self.debit_card_fee_fixed = debit_card_fee_fixed

        self.fee_records: List[FeeRecord] = []

        logger.info(
            f"Initialized fee calculator: "
            f"maker=${self.maker_fee:.4f}, taker=${self.taker_fee:.4f}"
        )

    def calculate_trading_fee(self, quantity: int, is_maker: bool = False) -> float:
        """
        Calculate trading fee.

        Args:
            quantity: Number of contracts
            is_maker: True if maker order, False if taker

        Returns:
            Fee amount
        """
        fee_per_contract = self.maker_fee if is_maker else self.taker_fee
        fee = quantity * fee_per_contract

        if fee > 0:
            self.record_fee("trading", fee, f"{'Maker' if is_maker else 'Taker'} fee for {quantity} contracts")

        return fee

    def calculate_withdrawal_fee(self) -> float:
        """
        Calculate withdrawal fee.

        Returns:
            Fee amount ($2 flat fee)
        """
        self.record_fee("withdrawal", self.withdrawal_fee, "ACH withdrawal")
        return self.withdrawal_fee

    def calculate_deposit_fee(self, amount: float, method: str = "ach") -> float:
        """
        Calculate deposit fee.

        Args:
            amount: Deposit amount
            method: "ach", "wire", or "debit_card"

        Returns:
            Fee amount
        """
        if method == "ach" or method == "wire":
            return 0.0
        elif method == "debit_card":
            fee = amount * self.debit_card_fee_pct + self.debit_card_fee_fixed
            self.record_fee("deposit", fee, f"Debit card deposit of ${amount:.2f}")
            return fee
        else:
            logger.warning(f"Unknown deposit method: {method}")
            return 0.0

    def record_fee(self, fee_type: str, amount: float, description: str):
        """
        Record a fee.

        Args:
            fee_type: Type of fee
            amount: Fee amount
            description: Description
        """
        record = FeeRecord(
            fee_type=fee_type,
            amount=amount,
            description=description,
            timestamp=datetime.now()
        )
        self.fee_records.append(record)
        logger.debug(f"Recorded fee: {fee_type} ${amount:.2f}")

    def get_total_fees(self, fee_type: str = None) -> float:
        """
        Get total fees.

        Args:
            fee_type: Optional filter by fee type

        Returns:
            Total fees
        """
        if fee_type is None:
            return sum(f.amount for f in self.fee_records)
        else:
            return sum(f.amount for f in self.fee_records if f.fee_type == fee_type)

    def get_fee_breakdown(self) -> dict:
        """
        Get fee breakdown by type.

        Returns:
            Dict mapping fee type to total
        """
        breakdown = {
            "trading": 0.0,
            "withdrawal": 0.0,
            "deposit": 0.0
        }

        for record in self.fee_records:
            breakdown[record.fee_type] = breakdown.get(record.fee_type, 0.0) + record.amount

        breakdown["total"] = sum(breakdown.values())
        return breakdown

    def __repr__(self) -> str:
        total = self.get_total_fees()
        return f"FeeCalculator(total_fees=${total:.2f})"
