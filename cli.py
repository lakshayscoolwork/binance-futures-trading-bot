"""Command-line interface for the Binance Futures Testnet trading bot."""

import typer
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from bot.client import BinanceClient
from bot.config import Config
from bot.exceptions import BotError
from bot.models import OrderRequest, OrderResponse
from bot.orders import OrderService
from bot.validators import validate_order

app = typer.Typer(help="Binance Futures Testnet trading bot.")
console = Console()

# Shared accent colours so every screen feels like one tool.
ACCENT = "bright_cyan"
MUTED = "grey62"


def _header(title: str, subtitle: str) -> None:
    """Print a consistent banner at the top of a command's output."""
    banner = Text.assemble(
        (f"{title}\n", f"bold {ACCENT}"),
        (subtitle, MUTED),
    )
    console.print()
    console.print(Panel(Align.center(banner), border_style=ACCENT, padding=(1, 2)))
    console.print()


def _success(message: str) -> None:
    """Print a success line with a leading check mark."""
    console.print(f"  [bold green]✓[/bold green] {message}")


def _error_panel(message: str) -> None:
    """Print an error inside a red panel so failures are impossible to miss."""
    body = Text.assemble(("✗  ", "bold red"), (message, "red"))
    console.print()
    console.print(Panel(body, title="[bold red]Error[/bold red]", border_style="red", padding=(1, 2)))
    console.print()


@app.command()
def doctor() -> None:
    """Check configuration and connectivity to Binance Futures Testnet."""
    _header("Doctor", "Configuration & connectivity check")
    try:
        config = Config()
        _success("Configuration loaded")

        client = BinanceClient(config)
        client.ping()
        _success("Connected to Binance Futures Testnet")

        server_time = client.get_server_time()
        _success(f"Server time retrieved: [{ACCENT}]{server_time}[/{ACCENT}]")

        console.print()
        console.print("  [bold green]All checks passed.[/bold green]")
        console.print()
    except BotError as error:
        _error_panel(str(error))
        raise typer.Exit(code=1)


@app.command()
def order(
    symbol: str = typer.Option(..., help="Trading pair, e.g. BTCUSDT"),
    side: str = typer.Option(..., help="BUY or SELL"),
    order_type: str = typer.Option(..., help="MARKET or LIMIT"),
    quantity: float = typer.Option(..., help="Order quantity"),
    price: float | None = typer.Option(None, help="Price (required for LIMIT)"),
) -> None:
    """Place a MARKET or LIMIT order on Binance Futures Testnet."""
    _header("Place Order", "Binance Futures Testnet")
    try:
        request = OrderRequest(
            symbol=symbol.upper(),
            side=side.upper(),
            order_type=order_type.upper(),
            quantity=quantity,
            price=price,
        )
        validate_order(request)
        _print_order_request(request)

        service = OrderService(BinanceClient(Config()))
        response = service.place_order(request)

        console.print()
        _success("Order placed successfully")
        _print_order_summary(response)
        console.print()
    except BotError as error:
        _error_panel(str(error))
        raise typer.Exit(code=1)


def _side_style(side: str) -> str:
    """Green for BUY, red for SELL — the trader's mental colour code."""
    return "bold green" if side == "BUY" else "bold red"


def _print_order_request(request: OrderRequest) -> None:
    """Print the order details as a Rich table before submitting."""
    table = Table(
        box=None,
        pad_edge=False,
        padding=(0, 2),
        title="[bold]Order Request[/bold]",
        title_justify="left",
    )
    table.add_column("Field", style=ACCENT, no_wrap=True)
    table.add_column("Value", style="white")

    price = str(request.price) if request.order_type == "LIMIT" else "—"
    table.add_row("Symbol", f"[bold]{request.symbol}[/bold]")
    table.add_row("Side", f"[{_side_style(request.side)}]{request.side}[/{_side_style(request.side)}]")
    table.add_row("Type", request.order_type)
    table.add_row("Quantity", str(request.quantity))
    table.add_row("Price", price)

    console.print(Panel(table, border_style=MUTED, padding=(1, 2), expand=False))


def _print_order_summary(response: OrderResponse) -> None:
    """Print an order result as a Rich table."""
    table = Table(
        box=None,
        pad_edge=False,
        padding=(0, 2),
        title="[bold]Order Summary[/bold]",
        title_justify="left",
    )
    table.add_column("Field", style=ACCENT, no_wrap=True)
    table.add_column("Value", style="white")

    avg_price = str(response.avg_price) if response.avg_price is not None else "—"
    table.add_row("Order ID", f"[bold]{response.order_id}[/bold]")
    table.add_row("Status", f"[green]{response.status}[/green]")
    table.add_row("Executed Quantity", str(response.executed_qty))
    table.add_row("Average Price", avg_price)

    console.print(Panel(table, border_style="green", padding=(1, 2), expand=False))


if __name__ == "__main__":
    app()
