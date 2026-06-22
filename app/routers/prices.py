from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests

router = APIRouter(prefix="/prices", tags=["Prices"])

COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"


# -----------------------------------------------------------------------
# Response Schemas
# -----------------------------------------------------------------------

class PriceResponse(BaseModel):
    coin_id: str
    symbol: str
    name: str
    current_price: float
    price_change_24h: float
    price_change_percentage_24h: float
    market_cap: float
    volume_24h: float


class SimplePriceResponse(BaseModel):
    coin_id: str
    usd: float


# -----------------------------------------------------------------------
# GET Single Coin Price
# -----------------------------------------------------------------------

@router.get("/{coin_id}", response_model=PriceResponse)
def get_coin_price(coin_id: str):
    """Get current price and market data for a single coin."""
    url = f"{COINGECKO_BASE_URL}/coins/markets"
    params = {
        "vs_currency": "usd",
        "ids": coin_id,
        "order": "market_cap_desc",
        "per_page": 1,
        "page": 1,
        "sparkline": False,
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        if not data:
            raise HTTPException(status_code=404, detail=f"Coin '{coin_id}' not found")
        coin = data[0]
        return PriceResponse(
            coin_id=coin["id"],
            symbol=coin["symbol"],
            name=coin["name"],
            current_price=coin["current_price"],
            price_change_24h=coin["price_change_24h"] or 0,
            price_change_percentage_24h=coin["price_change_percentage_24h"] or 0,
            market_cap=coin["market_cap"] or 0,
            volume_24h=coin["total_volume"] or 0,
        )
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="CoinGecko API timeout")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=502, detail=f"CoinGecko API error: {str(e)}")


# -----------------------------------------------------------------------
# GET Multiple Coins Price
# -----------------------------------------------------------------------

@router.get("/", response_model=list[PriceResponse])
def get_multiple_prices(coins: str = "bitcoin,ethereum,solana"):
    """Get prices for multiple coins. Pass comma-separated coin IDs."""
    url = f"{COINGECKO_BASE_URL}/coins/markets"
    params = {
        "vs_currency": "usd",
        "ids": coins,
        "order": "market_cap_desc",
        "sparkline": False,
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        if not data:
            raise HTTPException(status_code=404, detail="No coins found")
        return [
            PriceResponse(
                coin_id=coin["id"],
                symbol=coin["symbol"],
                name=coin["name"],
                current_price=coin["current_price"],
                price_change_24h=coin["price_change_24h"] or 0,
                price_change_percentage_24h=coin["price_change_percentage_24h"] or 0,
                market_cap=coin["market_cap"] or 0,
                volume_24h=coin["total_volume"] or 0,
            )
            for coin in data
        ]
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="CoinGecko API timeout")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=502, detail=f"CoinGecko API error: {str(e)}")