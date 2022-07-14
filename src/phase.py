class Phase():
    def __init__(self,stage):
        self.stage = stage

    def getMin(self):
        return self.stage.min

    def getMax(self):
        return self.stage.max