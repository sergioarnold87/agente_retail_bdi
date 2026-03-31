from loguru import logger

class PricingAgentOODA:
    def __init__(self, initial_price=100.0):
        self.state = "STABLE"
        self.current_price = initial_price

    def observe(self, stock_level, sales_velocity):
        return {"stock": stock_level, "velocity": sales_velocity}

    def orient(self, data):
        if data["velocity"] > 10 and data["stock"] < 25:
            self.state = "HIGH_DEMAND_SCARCITY"
        elif data["velocity"] < 3:
            self.state = "LOW_TRACTION"
        else:
            self.state = "STABLE"
        return self.state

    def decide(self):
        if self.state == "HIGH_DEMAND_SCARCITY":
            action, new_price = "UP", self.current_price * 1.10
        elif self.state == "LOW_TRACTION":
            action, new_price = "DOWN", self.current_price * 0.90
        else:
            action, new_price = "MAINTAIN", self.current_price
        return action, new_price

    def act(self, action, new_price):
        self.current_price = new_price
        logger.success(f"PRECIO: {action} | ${self.current_price:.2f} | Motivo: {self.state}")
