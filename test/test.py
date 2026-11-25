#additional notes: need to constantly stimulate neurons in order to get accurate results or the 'voltage' decays

import numpy as np
from flybrain import FlyBrain

#sensor inputs with test values
#values needed to test: 100 010 001 110 101 011 000 111
#Tested values: 100 110 010 001 000 101 011 111
left_ir =  1
right_ir = 1
front_distance = 1

#initialize flybrain
brain = FlyBrain(device="auto")
brain.reset(seed=0)

#select the input neurons
left_receptors = brain.cells(["LC4", "LPLC2"], side="L")
right_receptors = brain.cells(["LC4", "LPLC2"], side="R")

#select the output neurons
left_output = brain.cells(["DNp01"], side="L")
right_output = brain.cells(["DNp01"], side="R")

#stimulate the specific neurons
stimulated_groups = []

if left_ir == 1:
    stimulated_groups.append(left_receptors)

if right_ir == 1:
    stimulated_groups.append(right_receptors)

#for this test case distance sensor is boolean and stimulates both left and right
if front_distance == 1:
    stimulated_groups.append(left_receptors)
    stimulated_groups.append(right_receptors)

if stimulated_groups:
    stimulated_neurons = np.unique(
        np.concatenate(stimulated_groups)
    )
else:
    stimulated_neurons = np.array([], dtype=int)

#run simulation
left_spikes = 0
right_spikes = 0

simulation_steps = 50

for _ in range(simulation_steps):

    if len(stimulated_neurons) > 0:
        fired = brain.step(
            inject=((stimulated_neurons, 0.8),)
        )
    else:
        fired = brain.step()

    left_spikes += np.isin(fired, left_output).sum()
    right_spikes += np.isin(fired, right_output).sum()

#convert outputs to binary outputs
spike_threshold = 5

left_binary = int(left_spikes >= spike_threshold)
right_binary = int(right_spikes >= spike_threshold)

#display results
print("\n--- RESULTS ---")

print("Sensor inputs:")
print("Left IR:", left_ir)
print("Right IR:", right_ir)
print("Front distance:", front_distance)

print("\nNeural spike counts:")
print("Left DNp01:", left_spikes)
print("Right DNp01:", right_spikes)

print("\nBinary outputs:")
print("Left:", left_binary)
print("Right:", right_binary)
