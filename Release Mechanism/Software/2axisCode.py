import time
import math
import board
from cedargrove_nau7802 import NAU7802


# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

SAMPLES = 10
PRINT_INTERVAL_S = 0.25

# Updated 2-axis calibration based on the latest
# cleaner 10 N downward and 10 N sideways tests.

FX_FROM_A = -0.0000166644
FX_FROM_B =  0.0000000906

FY_FROM_A =  0.0000023923
FY_FROM_B =  0.0000082706


# --------------------------------------------------
# SETUP
# --------------------------------------------------

LoadCell = NAU7802(
    board.I2C(),
    address=0x2A,
    active_channels=2
)

print("Enabling NAU7802")
print(LoadCell.enable(True))


# --------------------------------------------------
# FUNCTIONS
# --------------------------------------------------

def read_raw(samples=10):

    total = 0

    for _ in range(samples):

        while not LoadCell.available():
            pass

        total += LoadCell.read()

    return total / samples


def read_channel(channel):

    LoadCell.channel = channel

    return read_raw(SAMPLES)


# --------------------------------------------------
# CALIBRATE NAU AND TARE
# --------------------------------------------------

print("REMOVE ALL FORCE")
print("Taring in 3 seconds...")
time.sleep(3)


LoadCell.channel = 1

print("Calibrating A")
print("Internal:", LoadCell.calibrate("INTERNAL"))
print("Offset:", LoadCell.calibrate("OFFSET"))

time.sleep(0.5)

zeroA = read_raw(50)


LoadCell.channel = 2

print("Calibrating B")
print("Internal:", LoadCell.calibrate("INTERNAL"))
print("Offset:", LoadCell.calibrate("OFFSET"))

time.sleep(0.5)

zeroB = read_raw(50)


print("Zero A:", zeroA)
print("Zero B:", zeroB)

print("READY")


# --------------------------------------------------
# MAIN LOOP
# --------------------------------------------------

while True:

    rawA = read_channel(1)
    rawB = read_channel(2)

    # Raw counts relative to unloaded tare
    A = rawA - zeroA
    B = rawB - zeroB

    # Convert coupled A/B measurements into
    # orthogonal force components
    Fx = (
        FX_FROM_A * A +
        FX_FROM_B * B
    )

    Fy = (
        FY_FROM_A * A +
        FY_FROM_B * B
    )

    # Resultant total force
    totalForceN = math.sqrt(
        Fx ** 2 +
        Fy ** 2
    )

    # Convert to pounds-force
    Fx_lb = Fx * 0.224809
    Fy_lb = Fy * 0.224809
    totalForceLb = totalForceN * 0.224809

    print(
        "A:",
        round(A, 0),
        "| B:",
        round(B, 0),
        "| Fx:",
        round(Fx, 2),
        "N /",
        round(Fx_lb, 2),
        "lb",
        "| Fy:",
        round(Fy, 2),
        "N /",
        round(Fy_lb, 2),
        "lb",
        "| TOTAL:",
        round(totalForceN, 2),
        "N /",
        round(totalForceLb, 2),
        "lb"
    )

    time.sleep(PRINT_INTERVAL_S)