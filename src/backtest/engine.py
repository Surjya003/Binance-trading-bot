import logging
from datetime import datetime

class BacktestEngine:
    def __init__(self, initial_balance_usdt=10000.0, initial_balance_asset=0.0, fee_rate=0.0004):
        self.balance_usdt = initial_balance_usdt
        self.balance_asset = initial_balance_asset
        self.fee_rate = fee_rate
        self.open_orders = []
        self.trade_history = []
        self.order_history = []
        self.current_price = 0.0
        self.logger = logging.getLogger('backtest_engine')

    def place_order(self, order):
        """
        Place an order in the simulated exchange.
        Order dict should contain: symbol, side, type, quantity, price (for limit), stop_price (for stop)
        """
        order['id'] = len(self.order_history) + 1
        order['status'] = 'NEW'
        order['timestamp'] = datetime.now() # In real backtest, this should be candle time
        
        self.open_orders.append(order)
        self.order_history.append(order)
        return order

    def cancel_order(self, order_id):
        for order in self.open_orders:
            if order['id'] == order_id:
                self.open_orders.remove(order)
                order['status'] = 'CANCELED'
                return True
        return False

    def process_candle(self, candle):
        """
        Process a single candle and check for order executions.
        Candle format: {open, high, low, close, time}
        """
        self.current_price = candle['close']
        
        # Iterate through a copy of open orders to allow modification during iteration
        for order in self.open_orders[:]:
            executed = False
            execution_price = 0.0

            if order['type'] == 'MARKET':
                executed = True
                execution_price = candle['open'] # Assume execution at open of next candle (or current close)
            
            elif order['type'] == 'LIMIT':
                if order['side'] == 'BUY':
                    if candle['low'] <= order['price']:
                        executed = True
                        execution_price = order['price']
                elif order['side'] == 'SELL':
                    if candle['high'] >= order['price']:
                        executed = True
                        execution_price = order['price']
            
            # TODO: Add Stop-Limit logic

            if executed:
                self._execute_order(order, execution_price)

    def _execute_order(self, order, price):
        cost = order['quantity'] * price
        fee = cost * self.fee_rate

        if order['side'] == 'BUY':
            if self.balance_usdt >= cost + fee:
                self.balance_usdt -= (cost + fee)
                self.balance_asset += order['quantity']
                self._finalize_order(order, price, fee)
            else:
                # Margin error / Insufficient funds
                pass 
        elif order['side'] == 'SELL':
            if self.balance_asset >= order['quantity']:
                self.balance_asset -= order['quantity']
                self.balance_usdt += (cost - fee)
                self._finalize_order(order, price, fee)
            else:
                # Insufficient asset
                pass

    def _finalize_order(self, order, price, fee):
        self.open_orders.remove(order)
        order['status'] = 'FILLED'
        order['fill_price'] = price
        order['fee'] = fee
        self.trade_history.append(order)
        # self.logger.info(f"Order filled: {order['side']} {order['quantity']} @ {price}")

    def get_portfolio_value(self):
        return self.balance_usdt + (self.balance_asset * self.current_price)
