import asyncio
from mavsdk import System

async def get_location(drone):
    async for position in drone.telemetry.position():
        return position.latitude_deg, position.longitude_deg

async def run():
    drone = System()
    await drone.connect(system_address="udp://:14540")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"-- Connected to drone!")
            break

    print("Waiting for drone to have a global position estimate...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("-- Global position estimate OK")
            break

    print("-- Arming")
    await drone.action.arm()

    print("-- Taking off")
    await drone.action.set_takeoff_altitude(10.0)
    await drone.action.takeoff()
    await asyncio.sleep(10)

    # Define the search area (a square for now)
    # The coordinates are in degrees
    search_area = [
        (47.3980, 8.5450),
        (47.3980, 8.5460),
        (47.3990, 8.5460),
        (47.3990, 8.5450)
    ]

    # Fly the grid pattern
    print("-- Flying grid pattern")
    for i in range(len(search_area)):
        print(f"-- Going to waypoint {i+1}")
        await drone.action.goto_location(search_area[i][0], search_area[i][1], 10.0, 0.0)
        await asyncio.sleep(10)

    print("-- Landing")
    await drone.action.land()

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(run())
