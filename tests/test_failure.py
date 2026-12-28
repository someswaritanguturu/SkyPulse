import subprocess
import sys

print("Starting simulated failure test...")

result = subprocess.run(
    [
        sys.executable,
        "-c",
        "raise RuntimeError('Simulated failure')"
    ]
)

print("Return code:", result.returncode)

if result.returncode != 0:
    print("SUCCESS: Parent process detected the failure.")
else:
    print("Unexpected success.")