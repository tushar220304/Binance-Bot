import os
import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceClient, BinanceAPIError
from bot.orders import place_order, format_order_response
from bot.validators import ValidationError

load_dotenv()

app = typer.Typer()
console = Console()

def get_client():
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")
    if not api_key or not api_secret:
        console.print("[red]Error: API_KEY and API_SECRET must be set in .env file[/red]")
        raise typer.Exit(1)
    return BinanceClient(api_key, api_secret)

@app.command()
def order(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading symbol (e.g., BTCUSDT)"),
    side: str = typer.Option(..., "--side", help="Order side (BUY/SELL)"),
    type: str = typer.Option(..., "--type", "-t", help="Order type (MARKET/LIMIT)"),
    quantity: float = typer.Option(..., "--quantity", "-q", help="Order quantity"),
    price: float = typer.Option(None, "--price", "-p", help="Order price (required for LIMIT)")
):
    client = get_client()
    result = place_order(client, symbol, side, type, quantity, price)
    console.print(format_order_response(result))

@app.command()
def menu():
    client = get_client()

    while True:
        console.print()
        console.print(Panel.fit(
            "[bold cyan]Binance Futures Testnet Bot[/bold cyan]",
            border_style="cyan"
        ))
        console.print()
        console.print("  1. Place an Order")
        console.print("  2. View Account Info")
        console.print("  3. Exit")
        console.print()

        choice = typer.prompt("Select option")

        if choice == "1":
            console.print()
            symbol = typer.prompt("Symbol", default="BTCUSDT")
            side = typer.prompt("Side (BUY/SELL)")
            order_type = typer.prompt("Type (MARKET/LIMIT)")
            quantity = typer.prompt("Quantity")

            price = None
            if order_type.upper() == "LIMIT":
                price = typer.prompt("Price")

            console.print()
            table = Table(title="Order Summary", show_header=False)
            table.add_row("Symbol", symbol)
            table.add_row("Side", side.upper())
            table.add_row("Type", order_type.upper())
            table.add_row("Quantity", str(quantity))
            if price:
                table.add_row("Price", str(price))
            console.print(table)
            console.print()

            confirm = typer.prompt("Confirm? (y/n)")

            if confirm.lower() == "y":
                result = place_order(client, symbol, side, order_type, quantity, price)
                console.print(format_order_response(result))
            else:
                console.print("[yellow]Order cancelled[/yellow]")

        elif choice == "2":
            try:
                account = client.get_account_info()
                console.print()
                console.print("[bold]Account Info[/bold]")
                console.print(f"  Can Trade:      {account.get('canTrade', 'N/A')}")
                console.print(f"  Total Balance:  {account.get('totalWalletBalance', 'N/A')} USDT")
                console.print(f"  Available:      {account.get('availableBalance', 'N/A')} USDT")
                console.print()
            except BinanceAPIError as e:
                console.print(f"[red]Error: {e.message}[/red]")

        elif choice == "3":
            console.print("[cyan]Goodbye![/cyan]")
            break

        else:
            console.print("[yellow]Invalid option[/yellow]")

if __name__ == "__main__":
    app()
