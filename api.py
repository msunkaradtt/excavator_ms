import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import time
import asyncio
import numpy as np
from excavator_arm_sim.simulation import Simulation
from excavator_arm_sim.controls import ControlSystem
from excavator_arm_sim.utils.plotting import SimulationPlotter

app = FastAPI()

@app.get("/")
async def read_root():
    return {"error": "Use WebSocket endpoint /simulate for real-time control"}

@app.websocket("/simulate")
async def simulate(websocket: WebSocket):
    try:
        await websocket.accept()
        is_connected = True
        while is_connected:
            # Wait for next command
            data = await websocket.receive_json()
            print(f"Received command: {data}")
            
            # Check that action was provided
            action = data.get("action", None)
            if action is None or action not in ["start_dig_cycle"]:
                await websocket.send_json({"error": "No or unknown action provided"})
                continue

            # Perform a digging cycle simulation
            if action == "start_dig_cycle":
                time_step = float(data.get("time_step", 0.1))
                steps = data.get("steps", None)
                if steps is None:
                    await websocket.send_json({"error": "No steps provided"})
                    continue

                # Parse the digging cycle steps from JSON message
                dig_cycle = []
                parse_success = True
                for step in steps:
                    try:
                        name = step["name"]
                        command = step["command"]
                        duration = int(step["duration"])
                        dig_cycle.append((name, command, duration))
                    except (KeyError, ValueError) as e:
                        await websocket.send_json({"error": f"Invalid step format: {step}. Error: {e}"})
                        parse_success = False
                        break
                if not parse_success:
                    continue

                # Initialize simulation and controller
                sim = Simulation()
                controller = ControlSystem(sim, sim.pump)
                plotter = SimulationPlotter()
                
                # Start the digging cycle
                current_time = 0.0
                for name, command, duration in dig_cycle:
                    controller.execute_command(command)
                    duration_time = np.arange(0, duration, time_step)
                    for step_progress in duration_time:
                        controller.update_hydraulics()
                        state = sim.run_step(delta_time=time_step)

                        # Send the current state back to the client
                        before_send = time.time()
                        await websocket.send_json({
                            "status": "running",
                            "action": action,
                            "step_name": name,
                            "state": { 
                                "boom_angle_deg": f'{state["boom_angle_deg"]:.1f}',
                                "stick_angle_deg": f'{state["stick_angle_deg"]:.1f}',
                                "bucket_angle_deg": f'{state["bucket_angle_deg"]:.1f}'
                            }
                        })
                        after_send = time.time()

                        # Log the current state for plotting
                        flow_rates = {
                            'boom': sim.excavator_arm.boom_cylinder.flow_rate_in,
                            'stick': sim.excavator_arm.stick_cylinder.flow_rate_in,
                            'bucket': sim.excavator_arm.bucket_cylinder.flow_rate_in
                        }
                        plotter.log_state(current_time, state, flow_rates)
                        
                        # Adjust sleep to maintain real-time pacing
                        sleep_duration = time_step - (after_send - before_send)
                        await asyncio.sleep(sleep_duration if sleep_duration > 0 else 0)

                        current_time += time_step

            # Send back the final response
            print(f"Completed action: {action}")
            await websocket.send_json({"status": "success", "action": action})

            # After completing the simulation, plot the results
            # plotter.plot_results()

    except WebSocketDisconnect:
        is_connected = False
    except Exception as e:
        print(f"WebSocket stream error: {e}")
    except any:
        print("WebSocket stream shutdown")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
