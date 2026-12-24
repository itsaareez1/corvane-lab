"""Talk to a program: read what it says, answer, read again.

    from talk import Program
    p = Program("locker")
    print(p.until(b"name?\\n"))
    p.say(b"Sam\\n")
    print(p.rest())
"""
import subprocess


class Program:
    def __init__(self, path):
        self.p = subprocess.Popen(["qemu-x86_64", path], env={}, bufsize=0,
                                  stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT)

    def until(self, end):
        """Everything up to and including the bytes `end`."""
        got = b""
        while not got.endswith(end):
            c = self.p.stdout.read(1)
            if not c:
                break
            got += c
        return got

    def say(self, data):
        self.p.stdin.write(data)

    def rest(self):
        """Everything until the program ends."""
        self.p.stdin.close()
        return self.p.stdout.read()
