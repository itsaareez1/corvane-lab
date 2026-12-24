"""Run a program without a shell, and check how it ended."""
import subprocess

result = subprocess.run(["dig", "+short", "@10.10.20.53",
                         "ns01.dmz.corvane.example"],
                        capture_output=True, text=True, timeout=10)
print(result.returncode, result.stdout.strip())
