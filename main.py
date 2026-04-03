import subprocess
import itertools
import pandas as pd
import time
import os
import re
import sys
import threading

# ----------------------------
# 1. Define servers and protocols
# ----------------------------

servers = [ 
    "Lygos", "Bicycle", "Tulip", "Stroopwafel",
    "Trade War", "Grand Central", "Wrigley", "Mountain", 
    "MIT", "Radiohall", "Lamar", "Chemin", "Hyggenhagen",
    "LEGO", "Sauna", "Tram", 
    "Keeper Willie", "1984", "Crumpets", "Biscuits", "The Tube",
    "United", "Khalifa"
]
protocols = ["ikev2:500", "udp:443"]

# ----------------------------
# 2. What to test
# ----------------------------
do_download = True
do_upload = True
do_ping = True

# ----------------------------
# 3. Timeouts
# ----------------------------
connect_timeout = 20   # seconds (0 = default Windscribe behavior)
test_timeout = 60      # HARD timeout per test

# ----------------------------
# Helpers
# ----------------------------
def wait_disconnected():
    while True:
        p = subprocess.run(
            ["windscribe-cli", "status"],
            capture_output=True,
            text=True
        )
        if "Disconnected" in p.stdout:
            return
        time.sleep(1)

def is_connected():
    p = subprocess.run(
        ["windscribe-cli", "status"],
        capture_output=True,
        text=True
    )
    return "Connected:" in p.stdout

# ----------------------------
# Main
# ----------------------------
results = []

for server, proto in itertools.product(servers, protocols):
    print(f"\n===== Connecting {server} with {proto} =====\n")

    subprocess.run(["windscribe-cli", "disconnect"], stdout=sys.stdout, stderr=sys.stderr)
    wait_disconnected()

    try:
        if connect_timeout > 0:
            subprocess.run(
                ["windscribe-cli", "connect", server, proto],
                timeout=connect_timeout
            )
        else:
            subprocess.run(["windscribe-cli", "connect", server, proto])
    except subprocess.TimeoutExpired:                      
        print(f"Connection timed out ({connect_timeout}s)")
        results.append({
            "Server": server,
            "Protocol": proto.split(":")[0],
            "Port": proto.split(":")[1],
            "Download (Mbps)": "time_out",
            "Upload (Mbps)": "time_out",
            "Ping (ms)": "time_out"
        })
        continue

    time.sleep(2)

    if not is_connected():
        print("Connection timed out (default Windscribe time out)\n")
        results.append({
            "Server": server,
            "Protocol": proto.split(":")[0],
            "Port": proto.split(":")[1],
            "Download (Mbps)": "Fail",
            "Upload (Mbps)": "Fail",
            "Ping (ms)": "Fail"
        })
        continue

    # Shared state for thread
    state = {
        "download": None,
        "upload": None,
        "ping": None,
        "timed_out": False
    }

    def run_test():
        try:
            # -------- Speedtest (download/upload) --------
            if do_download or do_upload:
                cmd = ["python", "-m", "speedtest"]
                if not do_download:
                    cmd.append("--no-download")
                if not do_upload:
                    cmd.append("--no-upload")

                print("Running Speedtest (live output)...\n")

                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    universal_newlines=True,
                    bufsize=1
                )

                for line in iter(proc.stdout.readline, ''):
                    print(line, end='')

                    if do_ping and state["ping"] is None:
                        m = re.search(r": ([\d.]+) ms", line)
                        if m:
                            state["ping"] = float(m.group(1))

                    if do_download and state["download"] is None:
                        m = re.search(r"Download: ([\d.]+)", line)
                        if m:
                            state["download"] = float(m.group(1))

                    if do_upload and state["upload"] is None:
                        m = re.search(r"Upload: ([\d.]+)", line)
                        if m:
                            state["upload"] = float(m.group(1))

                proc.wait()

            # -------- True ping-only mode --------
            elif do_ping:
                print("Running Ping-only test (Speedtest server selection)...\n")

                proc = subprocess.Popen(
                    ["python", "-m", "speedtest", "--no-download", "--no-upload"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    universal_newlines=True,
                    bufsize=1
                )

                for line in iter(proc.stdout.readline, ''):
                    print(line, end='')
                    m = re.search(r": ([\d.]+) ms", line)
                    if m:
                        state["ping"] = float(m.group(1))
                        proc.terminate()
                        break

                proc.wait()

        except Exception:
            state["timed_out"] = True

    t = threading.Thread(target=run_test)
    t.start()
    t.join(timeout=test_timeout)

    if t.is_alive():
        print("\nTest timed out (60s). Skipping...\n")
        state["timed_out"] = True

    subprocess.run(["windscribe-cli", "disconnect"], stdout=sys.stdout, stderr=sys.stderr)
    wait_disconnected()

    results.append({
        "Server": server,
        "Protocol": proto.split(":")[0],
        "Port": proto.split(":")[1],
        "Download (Mbps)": "time_out" if state["timed_out"] else state["download"] if do_download else None,
        "Upload (Mbps)": "time_out" if state["timed_out"] else state["upload"] if do_upload else None,
        "Ping (ms)": "time_out" if state["timed_out"] else state["ping"] if do_ping else None
    })

# ----------------------------
# Save Excel
# ----------------------------
output = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "windscribe_speedtest_results.xlsx"
)
pd.DataFrame(results).to_excel(output, index=False)
print(f"\nResults saved to {output}")

# ----------------------------
# Final disconnect
# ----------------------------
print("\nDisconnecting Windscribe after all tests...")
subprocess.run(["windscribe-cli", "disconnect"], stdout=sys.stdout, stderr=sys.stderr)
wait_disconnected()
