"""Take options from the command line with argparse."""
import argparse

parser = argparse.ArgumentParser(description="Example scanner options")
parser.add_argument("target", help="address or network")
parser.add_argument("-p", "--ports", default="22,80,443")
parser.add_argument("-t", "--timeout", type=float, default=1.0)
args = parser.parse_args()
ports = [int(p) for p in args.ports.split(",")]
print(args.target, ports, args.timeout)
