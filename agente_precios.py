from loguru import logger

class PricingAgentOODA:
    def __init__(self, initial_price=100.0):
        self.state = "STABLE"
        self.current_price = initial_price
        self.cost_base = 80.0  # Costo de reposición sagrado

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
        """Lógica de producción (Actual)"""
        if self.state == "HIGH_DEMAND_SCARCITY":
            action, new_price = "UP", self.current_price * 1.10
        elif self.state == "LOW_TRACTION":
            action, new_price = "DOWN", self.current_price * 0.90
        else:
            action, new_price = "MAINTAIN", self.current_price
        return action, new_price

    def shadow_decide(self, current_stock):
        """Lógica experimental (Shadow Mode)"""
        # Si el stock es alto, intenta una penetración de mercado agresiva
        if current_stock > 40:
            shadow_price = self.cost_base * 1.15 # Margen pequeño
        else:
            shadow_price = self.cost_base * 1.50 # Margen alto
        return shadow_price
