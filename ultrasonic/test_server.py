
from fastapi import FastAPI
from ultrasonic.routes import router


class MockSensor:
    def __init__(self, distance):
        self.distance = distance

    def read_distance(self):
        return self.distance
        


app = FastAPI()

# Simulated ultrasonic sensors
app.state.ultrasonic_sensors = {
    1: MockSensor(15.4),
    2: MockSensor(85.7)
}

app.include_router(router)
