import hashlib
import hmac
import time
import httpx
from .logger import setup_logger

class BinanceAPIError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")

class BinanceClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret
        self.logger = setup_logger()

    def _sign(self, params):
        params["timestamp"] = int(time.time() * 1000)
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method, endpoint, params=None):
        if params is None:
            params = {}

        params = self._sign(params)

        headers = {
            "X-MBX-APIKEY": self.api_key
        }

        url = f"{self.BASE_URL}{endpoint}"

        safe_params = {k: v for k, v in params.items() if k != "signature"}
        self.logger.debug(f"{method} {endpoint} params={safe_params}")

        try:
            with httpx.Client() as client:
                if method == "GET":
                    response = client.get(url, params=params, headers=headers)
                elif method == "POST":
                    response = client.post(url, params=params, headers=headers)
                elif method == "DELETE":
                    response = client.delete(url, params=params, headers=headers)
                else:
                    raise ValueError(f"Unsupported method: {method}")

            self.logger.debug(f"Response {response.status_code}: {response.text[:500]}")

            data = response.json()

            if "code" in data and data["code"] < 0:
                self.logger.error(f"Binance API Error {data['code']}: {data.get('msg', 'Unknown error')}")
                raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

            return data

        except httpx.TimeoutException:
            self.logger.error("Request timeout")
            raise BinanceAPIError(-1, "Request timeout")
        except httpx.RequestError as e:
            self.logger.error(f"Network error: {str(e)}")
            raise BinanceAPIError(-1, f"Network error: {str(e)}")

    def place_order(self, symbol, side, order_type, quantity, price=None):
        self.logger.info(f"Placing order: {side} {order_type} {quantity} {symbol}" + (f" @ {price}" if price else ""))

        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        response = self._request("POST", "/fapi/v1/order", params)

        self.logger.info(f"Order {response.get('orderId')} {response.get('status')} — {response.get('executedQty')} {symbol} @ {response.get('avgPrice')}")

        return response

    def get_account_info(self):
        self.logger.info("Getting account info")
        return self._request("GET", "/fapi/v2/account")
