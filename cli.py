#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.
Uses Click for command parsing and Rich for styled terminal output.
"""

import os
import sys

import click
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.logging_config import setup_logging
from bot.orders import OrderManager
from bot.validators import ValidationError

# Initialize Rich console
console = Console()


def print_request_summary(symbol, side, order_type, quantity, price, stop_price):
    """Print a styled order request summary table."""
    table = Table(title="📋 Order Request Summary", show_header=True, header_style="bold cyan")
    table.add_column("Parameter", style="bold")
    table.add_column("Value", style="green")

    table.add_row("Symbol", symbol)
    table.add_row("Side", f"[{'green' if side == 'BUY' else 'red'}]{side}[/]")
    table.add_row("Order Type", order_type)
    table.add_row("Quantity", str(quantity))

    if price is not None:
        table.add_row("Price", str(price))
    if stop_price is not None:
        table.add_row("Stop Price", str(stop_price))

    console.print()
    console.print(table)
    console.print()


def print_order_response(result: dict, success: bool):
    """Print a styled order response table."""
    if success:
        table = Table(title="✅ Order Response", show_header=True, header_style="bold green")
    else:
        table = Table(title="❌ Order Failed", show_header=True, header_style="bold red")

    table.add_column("Field", style="bold")
    table.add_column("Value", style="yellow")

    for key, value in result.items():
        table.add_row(key, str(value))

    console.print(table)
    console.print()


@click.group()
@click.version_option(version="1.0.0", prog_name="Trading Bot")
def cli():
    """🤖 Binance Futures Testnet Trading Bot

    Place Market, Limit, and Stop-Limit orders on Binance Futures Testnet (USDT-M).
    """
    pass


@cli.command()
@click.option("--symbol", required=True, type=str, help="Trading pair (e.g., BTCUSDT)")
@click.option(
    "--side",
    required=True,
    type=click.Choice(["BUY", "SELL"], case_sensitive=False),
    help="Order side",
)
@click.option(
    "--type",
    "order_type",
    required=True,
    type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False),
    help="Order type",
)
@click.option("--quantity", required=True, type=float, help="Order quantity")
@click.option("--price", type=float, default=None, help="Limit price (required for LIMIT/STOP_LIMIT)")
@click.option("--stop-price", type=float, default=None, help="Stop trigger price (required for STOP_LIMIT)")
def order(symbol, side, order_type, quantity, price, stop_price):
    """Place an order on Binance Futures Testnet.

    \b
    Examples:
        # Market buy
        python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

        # Limit buy
        python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000

        # Stop-limit sell
        python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 80000 --stop-price 81000
    """
    # Load environment variables
    load_dotenv()

    # Initialize logging
    logger = setup_logging()

    # Normalize inputs
    symbol = symbol.upper()
    side = side.upper()
    order_type = order_type.upper()

    # Print request summary
    print_request_summary(symbol, side, order_type, quantity, price, stop_price)

    # Get API credentials
    api_key = os.getenv("BINANCE_TESTNET_API_KEY")
    api_secret = os.getenv("BINANCE_TESTNET_API_SECRET")

    if not api_key or not api_secret:
        console.print(
            Panel(
                "[bold red]Error:[/bold red] API credentials not found!\n\n"
                "Set the following environment variables or create a .env file:\n"
                "  • BINANCE_TESTNET_API_KEY\n"
                "  • BINANCE_TESTNET_API_SECRET\n\n"
                "Register at: https://testnet.binancefuture.com",
                title="⚠️  Configuration Error",
                border_style="red",
            )
        )
        logger.error("API credentials not found in environment variables")
        sys.exit(1)

    try:
        # Initialize client and sync time
        client = BinanceFuturesClient(api_key, api_secret)
        client.sync_time()

        # Initialize order manager
        manager = OrderManager(client)

        # Place order based on type
        if order_type == "MARKET":
            result = manager.place_market_order(symbol, side, quantity)
        elif order_type == "LIMIT":
            result = manager.place_limit_order(symbol, side, quantity, price)
        elif order_type == "STOP_LIMIT":
            result = manager.place_stop_limit_order(symbol, side, quantity, price, stop_price)
        else:
            raise ValidationError(f"Unsupported order type: {order_type}")

        # Print success
        print_order_response(result, success=True)
        console.print(
            Panel(
                f"[bold green]Order placed successfully![/bold green]\n"
                f"Order ID: [bold]{result['orderId']}[/bold] | Status: [bold]{result['status']}[/bold]",
                title="🎉 Success",
                border_style="green",
            )
        )
        logger.info("Order completed successfully: orderId=%s", result["orderId"])

    except ValidationError as e:
        console.print(Panel(f"[bold red]Validation Error:[/bold red] {e}", title="⚠️  Invalid Input", border_style="red"))
        logger.error("Validation error: %s", e)
        sys.exit(1)

    except BinanceAPIError as e:
        console.print(
            Panel(
                f"[bold red]API Error:[/bold red] {e.message}\n"
                f"Error Code: {e.code} | HTTP Status: {e.status_code}",
                title="❌ Binance API Error",
                border_style="red",
            )
        )
        logger.error("Binance API error: %s", e)
        sys.exit(1)

    except Exception as e:
        console.print(
            Panel(
                f"[bold red]Unexpected Error:[/bold red] {type(e).__name__}: {e}",
                title="💥 Error",
                border_style="red",
            )
        )
        logger.exception("Unexpected error occurred")
        sys.exit(1)


if __name__ == "__main__":
    cli()
