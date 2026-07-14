from core.execution_layer import ExecutionLayer
from core.event_bus import bus

class ActionMapper:
    def __init__(self):
        self.execution = ExecutionLayer()

    def process(self, logical_action, data=None):
        """
        Receives a logical action string from the ProfileManager and routes it
        to the ExecutionLayer.
        """
        if logical_action:
            self.execution.execute(logical_action, data)
            bus.emit("ACTION_EXECUTED", {"action": logical_action, "data": data})
