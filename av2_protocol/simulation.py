from av2_protocol.protocol import Outcome


class FakeClock:
    def __init__(self):
        self.now = 0

    def advance(self, seconds):
        if seconds < 0:
            raise ValueError("clock cannot move backward")
        self.now += seconds


class FakeAdapter:
    """Synthetic adapter only; effects are recorded in memory, never sent."""

    def __init__(self):
        self.sends = []
        self.probes = []
        self.effects = {}
        self.plans = {}
        self.probe_plans = {}

    def send(self, key, operation, expected):
        self.sends.append((key, operation))
        plan = self.plans.get(operation, [])
        outcome = plan.pop(0) if plan else Outcome("applied")
        if outcome == "timeout-after-success":
            self.effects.setdefault(key, (operation, expected))
            return Outcome("unknown")
        if outcome == "crash-after-success":
            self.effects.setdefault(key, (operation, expected))
            raise RuntimeError("simulated interruption")
        if outcome.status == "applied":
            self.effects.setdefault(key, (operation, expected))
        return outcome

    def probe(self, key):
        self.probes.append(key)
        plan = self.probe_plans.get(key, [])
        if plan:
            return plan.pop(0)
        return Outcome("applied" if key in self.effects else "unknown")
