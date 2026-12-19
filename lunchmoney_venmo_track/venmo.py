import sqlite3
from contextlib import ExitStack, closing
from datetime import UTC, datetime

import structlog
from venmo_api import Client, Transaction

from lunchmoney_venmo_track.lunchmoney import update_lunchmoney_transactions

log = structlog.get_logger()


class VenmoApiError(Exception):
    pass


class RemainingBalanceError(Exception):
    pass


def process_venmo_transactions(
    token: str,
    db_path: str | None = None,
    lunchmoney_token: str | None = None,
    lunchmoney_category: str | None = None,
    dry_run: bool = False,
    skip_transfer: bool = False,
    allow_remaining: bool = False,
) -> None:
    """
    Process Venmo transactions: cash out balance and sync with Lunch Money.
    """

    if (
        lunchmoney_token is not None
        and lunchmoney_token != ""
        and (db_path is None or db_path == "")
    ):
        raise ValueError("db_path must be specified to use the LM integration")

    if (lunchmoney_token is None) != (lunchmoney_category is None):
        raise ValueError(
            "Both lunchmoney_token and lunchmoney_category are required for LM integration"
        )

    with ExitStack() as stack:
        db: sqlite3.Connection | None = None

        # Setup transactions table
        if db_path is not None:
            db = stack.enter_context(closing(sqlite3.connect(db_path)))
            db.cursor().execute(
                """
                CREATE TABLE IF NOT EXISTS seen_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_type TEXT NOT NULL,
                    transaction_id TEXT NOT NULL,
                    amount INT NOT NULL,
                    note TEXT NOT NULL,
                    target_actor TEXT NOT NULL,
                    lunchmoney_transaction_id INT,
                    date_created TEXT DEFAULT (datetime('now')),
                    payment_date TEXT
                );"""
            )

        _process_venmo_with_db(
            db=db,
            token=token,
            lunchmoney_token=lunchmoney_token,
            lunchmoney_category=lunchmoney_category,
            dry_run=dry_run,
            skip_transfer=skip_transfer,
            allow_remaining=allow_remaining,
        )


def _process_venmo_with_db(
    db: sqlite3.Connection | None,
    token: str,
    lunchmoney_token: str | None,
    lunchmoney_category: str | None,
    dry_run: bool,
    skip_transfer: bool,
    allow_remaining: bool,
) -> None:

    # Get list of know transaction IDs
    seen_transaction_ids: list[str] | None = None

    if db:
        cursor = db.cursor()
        cursor.execute("SELECT transaction_id FROM seen_transactions")
        seen_transaction_ids = [row[0] for row in cursor.fetchall()]

    log.info("processing venmo transactions", timestamp=datetime.now(tz=UTC))

    # Venmo API client
    venmo = Client(access_token=token)

    me = venmo.my_profile()
    if not me:
        raise VenmoApiError("Failed to load Venmo profile")

    assert isinstance(me.balance, int)
    current_balance: int = me.balance

    if current_balance == 0 and not db:
        log.info("venmo balance is zero", balance=0)
        return

    log.info("current venmo balance", balance=current_balance / 100)

    # XXX: There may be some leftover amount if the transactions do not match
    # up exactly to the current account balance.
    remaining_balance = current_balance

    income_transactions: list[Transaction] = []
    expense_transactions: list[Transaction] = []

    transactions = venmo.user.get_user_transactions(user=me)

    if transactions is None:
        raise VenmoApiError("Failed to load transactions")

    # Produce a list of eligible transactions
    for transaction in transactions:
        if seen_transaction_ids is not None and transaction.id in seen_transaction_ids:
            continue

        is_expense = transaction.payee.username != me.username

        if is_expense:
            expense_transactions.append(transaction)
            continue

        # when skipping transfers, capture all income for LM tracking since the balance may already be zeroed by a prior cashout
        if skip_transfer:
            income_transactions.append(transaction)
            continue

        # only track income transactions until we've exhausted the current balance
        if transaction.amount <= remaining_balance:
            remaining_balance = remaining_balance - transaction.amount
            income_transactions.append(transaction)

    log.info(
        "transaction counts",
        income_count=len(income_transactions),
        expense_count=len(expense_transactions),
        remaining_balance=remaining_balance / 100,
    )

    for transaction in income_transactions:
        log.info(
            "income transaction identified",
            amount=transaction.amount / 100,
            actor=transaction.payer.display_name,
            note=transaction.note,
        )

    if remaining_balance > 0:
        log.info("extra balance identified", amount=remaining_balance / 100)

    for transaction in expense_transactions:
        log.info(
            "expense transaction identified",
            amount=transaction.amount / 100,
            actor=transaction.payee.display_name,
            note=transaction.note,
        )

    # Nothing left to do in dry-run mode
    if dry_run:
        log.info("dry-run enabled, skipping transfers and db writes")
        return

    # fail loudly so cron monitoring alerts instead of silently skipping transfers and DB/LM syncs
    if not skip_transfer and not allow_remaining and remaining_balance > 0:
        log.error(
            "remaining balance present and --allow-remaining is false, skipping transfers",
            remaining_balance=remaining_balance / 100,
        )
        raise RemainingBalanceError(
            f"Remaining balance of ${remaining_balance / 100:.2f} cannot be matched to transactions"
        )

    # Do the transactions
    if skip_transfer:
        log.info("skip-transfer enabled, skipping bank transfers")
    else:
        for transaction in income_transactions:
            log.info("initiating transfer for income", amount=transaction.amount / 100)
            venmo.transfer.initiate_transfer(amount=transaction.amount)

        if remaining_balance > 0:
            log.info(
                "initiating transfer for remaining balance",
                amount=remaining_balance / 100,
            )
            venmo.transfer.initiate_transfer(amount=remaining_balance)

    # Update seen expense transaction
    if db:
        query = """
        INSERT INTO seen_transactions
        (transaction_type, transaction_id, amount, note, target_actor, payment_date)
        VALUES(?, ?, ?, ?, ?, ?)
        """

        def _payment_date(t: Transaction) -> str:
            epoch = t.date_completed or t.date_created
            return datetime.fromtimestamp(epoch, tz=UTC).date().isoformat()

        records = [
            *[
                (
                    "income",
                    t.id,
                    t.amount,
                    t.note,
                    t.payer.display_name,
                    _payment_date(t),
                )
                for t in income_transactions
            ],
            *[
                (
                    "expense",
                    t.id,
                    t.amount,
                    t.note,
                    t.payee.display_name,
                    _payment_date(t),
                )
                for t in expense_transactions
            ],
        ]
        cursor = db.cursor()
        cursor.executemany(query, records)
        db.commit()

    # Update lunchmoney transactions
    if (
        db
        and lunchmoney_token is not None
        and lunchmoney_token != ""
        and lunchmoney_category is not None
        and lunchmoney_category != ""
    ):
        update_lunchmoney_transactions(
            db,
            lunchmoney_token,
            lunchmoney_category,
        )

    log.info("venmo processing completed")
