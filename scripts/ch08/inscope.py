"""inscope.py: check targets against the scope before you test them.
Usage: python3 inscope.py SCOPE_FILE EXCLUDE_FILE TARGET...
Exit status 0 only if every target is in scope.
"""
import ipaddress
import sys


def load(path):
    nets = []
    for line in open(path):
        line = line.split("#")[0].strip()
        if line:
            nets.append(ipaddress.ip_network(line, strict=False))
    return nets


scope, exclude = load(sys.argv[1]), load(sys.argv[2])
ok = True
for target in sys.argv[3:]:
    try:
        net = ipaddress.ip_network(target, strict=False)
    except ValueError:
        print(f"{target:<18} NOT AN ADDRESS: resolve names first")
        ok = False
        continue
    inside = any(net.subnet_of(s) for s in scope
                 if s.version == net.version)
    hit = [str(x) for x in exclude
           if x.version == net.version and net.overlaps(x)]
    if not inside:
        print(f"{target:<18} OUT OF SCOPE")
        ok = False
    elif hit:
        print(f"{target:<18} OVERLAPS EXCLUSION {', '.join(hit)}")
        ok = False
    else:
        print(f"{target:<18} in scope")
sys.exit(0 if ok else 1)
