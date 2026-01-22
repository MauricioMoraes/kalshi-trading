#!/usr/bin/env python3
"""Test the Kalshi SDK directly."""

import asyncio
from kalshi_python_async import KalshiClient

async def test():
    print("Testing Kalshi SDK...")

    # Load private key
    with open("/home/mauricio/Downloads/demo-mint-pc.txt", 'r') as f:
        private_key = f.read()

    # Initialize client with Configuration
    from kalshi_python_async import Configuration, KalshiAuth

    # Try demo key_id (demo accounts might use a standard ID)
    key_id = "demo"  # or could be empty ""

    # Create auth handler
    auth = KalshiAuth(key_id=key_id, private_key_pem=private_key)

    # Create configuration
    config = Configuration(
        host="https://demo-api.kalshi.co"
    )

    # Initialize client
    client = KalshiClient(configuration=config)

    print("Client initialized")

    # Try to get balance
    try:
        balance = await client.get_balance()
        print(f"Balance: {balance}")
    except Exception as e:
        print(f"Error: {e}")
        print(f"Error type: {type(e)}")

    # Try to get markets
    try:
        markets = await client.get_markets(limit=3)
        print(f"Markets: {markets}")
    except Exception as e:
        print(f"Error getting markets: {e}")

if __name__ == "__main__":
    asyncio.run(test())
