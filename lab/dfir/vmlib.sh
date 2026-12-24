# vmlib.sh: start and stop the one virtual machine of Chapter 38.
# Sourced by the lab's scripts inside the container kali-dfir.
# The option la57=off matters: with five-level page tables in the
# machine, Volatility 3 finds no process in its memory.
VM=/vm
MAC=52:54:00:38:00:07
GUEST=10.38.7.57
SSH="ssh -i $VM/lab_key -o StrictHostKeyChecking=no \
  -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5"

net_up() {      # the machine's whole world: one bridge inside this container
  ip link show det0 > /dev/null 2>&1 && return
  ip link add det0 type bridge
  ip addr add 10.38.7.1/24 dev det0       # the "router" and resolver
  ip addr add 10.38.7.21/24 dev det0      # where its user logs in from
  ip addr add 203.0.113.80/32 dev det0    # the "internet"
  ip link set det0 up
  ip tuntap add dev tap0 mode tap
  ip link set tap0 master det0 up
}

net_down() {    # take the bridge away again
  ip link del tap0 2> /dev/null; ip link del det0 2> /dev/null; true
}

vm_start() {    # vm_start DISK "YYYY-MM-DDTHH:MM:SS" [extra qemu options]
  disk=$1; when=$2; shift 2
  : > /vm/console.log
  accel=tcg,thread=multi; [ -w /dev/kvm ] && accel=kvm
  qemu-system-x86_64 -name tw-ws07 -machine q35 -accel $accel \
    -cpu max,la57=off -smp 2 -m 512 -display none \
    -serial file:$VM/console.log \
    -qmp unix:$VM/qmp.sock,server=on,wait=off \
    -drive file="$disk",if=virtio,discard=unmap \
    -netdev tap,id=n0,ifname=tap0,script=no,downscript=no \
    -device virtio-net-pci,netdev=n0,mac=$MAC \
    -rtc base="$when",clock=vm \
    -daemonize -pidfile $VM/qemu.pid "$@"
}

vm_wait_up() {  # until the login prompt stands on its console
  for _ in $(seq 300); do
    grep -q "tw-ws07 login:" $VM/console.log 2> /dev/null && return 0
    sleep 1
  done
  return 1
}

vm_wait_off() { # until QEMU has ended
  while [ -s /vm/qemu.pid ] && kill -0 "$(cat /vm/qemu.pid 2> /dev/null)" 2> /dev/null
  do sleep 1; done
  : > /vm/qemu.pid
}

qmp() {         # qmp '{"execute": ...}': one command to the hypervisor
  printf '%s\n%s\n' '{"execute":"qmp_capabilities"}' "$1" |
    socat -t 600 - UNIX-CONNECT:$VM/qmp.sock | tail -1
}
