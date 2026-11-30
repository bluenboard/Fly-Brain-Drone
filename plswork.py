
import serial
import time
import numpy as np
from flybrain import FlyBrain

#usb port used
port = "/dev/cu.usbserial-0001"
#communication speed
baud = 115200

#distance until considered obstacle
o_dist = 20

#obstacle detected or not
#0 = detected
#1 = not detected
o_detect = 0

#simulation runs 50 steps
sim_step = 50
#strength applied to neurons
stim_strength = 0.8
#minimum neural activity to give an output
min_neural = 5

print("initializing fly brain")

#creates instance of fly brain
brain = FlyBrain(device="auto")
brain.reset(seed=0)

#selected input neurons - from tests
left_receptors = brain.cells(["LC4", "LPLC2"], side="L")
right_receptors = brain.cells(["LC4", "LPLC2"], side="R")

#selected output neurons - from tests
left_output = brain.cells(["DNp01"], side="L")
right_output = brain.cells(["DNp01"], side="R")

print("fly brain initialized")

#gets readings from sensor serial
def read_sensor_data(line):
    try:
        parts = line.split(",")
        if len(parts) != 4 or parts[0] != "S":
            return None
        distance = float(parts[1])
        left_raw = int(parts[2])
        right_raw = int(parts[3])

        return distance, left_raw, right_raw

    except (ValueError, IndexError):
        return None

#retrieve most recent valid data
#to use newest available instead of using the old data
def read_latest_sensor_data(esp):
    while True:
        line = esp.readline().decode("utf-8", errors="replace").strip()

        sensor_data = read_sensor_data(line)

        if sensor_data is not None:
            latest = sensor_data
            break

    while esp.in_waiting > 0:

        line = esp.readline().decode("utf-8", errors="replace").strip()

        sensor_data = read_sensor_data(line)

        if sensor_data is not None:
            latest = sensor_data

    return latest

#converts to binary inputs for fly
def convert_sensor_data(distance, left_raw, right_raw):
    #ir sensors
    left_ir = int(left_raw == o_detect)
    right_ir = int(right_raw == o_detect)

    #ultrasonic sensor
    front_distance = int(distance > 0 and distance <= o_dist)

    return left_ir, right_ir, front_distance

#stimulates selected neurons
def run_brain(left_ir, right_ir, front_distance):
    #empty list
    stimulated_groups = []

    #sensor stimulations
    if left_ir == 1:
        stimulated_groups.append(left_receptors)

    if right_ir == 1:
        stimulated_groups.append(right_receptors)

    if front_distance == 1:
        stimulated_groups.append(left_receptors)
        stimulated_groups.append(right_receptors)

    #combined results from sensors
    if stimulated_groups:
        stimulated_neurons = np.unique(np.concatenate(stimulated_groups))

    else:
        stimulated_neurons = np.array([], dtype=int)

    #spike counters
    left_spikes = 0
    right_spikes = 0

    #runs simulation
    for _ in range(sim_step):
        #apply stimulation to neurons
        if len(stimulated_neurons) > 0:
            fired = brain.step(inject=((stimulated_neurons, stim_strength),))
        else:
            fired = brain.step()

        #counts neuron activity
        left_spikes += np.isin(fired, left_output).sum()
        right_spikes += np.isin(fired, right_output).sum()

    #converts spikes to binary outputs
    left_binary = int(left_spikes >= min_neural)
    right_binary = int(right_spikes >= min_neural)

    return left_spikes, right_spikes, left_binary, right_binary


#converts binary outputs to motor commands
def determine_command(left_binary, right_binary):
    if left_binary == 1 and right_binary == 1:
        return "S"
    elif left_binary == 1:
        return "L"
    elif right_binary == 1:
        return "R"
    else:
        return "F"

#main program
esp = None
try:
    print("\nconnecting to ESP32")

    esp = serial.Serial(
        port,
        baud,
        timeout=1
    )

    #pause 2 seconds
    time.sleep(2)
    esp.reset_input_buffer()

    print("connected to ESP32")
    print("starting autonomous control\n")

    while True:
        #read sensor values
        sensor_data = read_latest_sensor_data(esp)

        distance, left_raw, right_raw = sensor_data

        #convert readings to inputs
        left_ir, right_ir, front_distance = convert_sensor_data(
            distance, left_raw, right_raw
        )

        #run fly brain
        left_spikes, right_spikes, left_binary, right_binary = run_brain(
            left_ir, right_ir, front_distance
        )

        #get motor commands
        command = determine_command(
            left_binary, right_binary
        )

        #send commands to esp32
        esp.write(command.encode("utf-8"))

        #display results
        print("--------------------------------")
        print(f"Distance: {distance:.2f} cm")
        print(f"Left IR raw: {left_raw} -> {left_ir}")
        print(f"Right IR raw: {right_raw} -> {right_ir}")
        print(f"Front obstacle: {front_distance}")

        print(f"Left DNp01 spikes: {left_spikes}")
        print(f"Right DNp01 spikes: {right_spikes}")

        print(f"Left output: {left_binary}")
        print(f"Right output: {right_binary}")

        print(f"Motor command: {command}")

except KeyboardInterrupt:

    print("\nStopping car...")

except Exception as e:

    print("\nError:", e)

finally:

    if esp is not None:

        #stop motors before closing connection
        esp.write(b"S")
        time.sleep(0.1)
        esp.close()

    print("Controller stopped.")
