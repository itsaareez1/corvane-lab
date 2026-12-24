#!/usr/bin/env python3
"""Ask the training server whether it's still there.  ./ask.py TEXT"""
import socket
import sys

text = sys.argv[1].encode()
length = len(text)
s = socket.create_connection(("127.0.0.1", 4433), 2)
s.sendall(b"\x01" + length.to_bytes(2, "big") + text)
answer = b""
while part := s.recv(65536):
    answer += part
print(len(answer), "bytes back")
print("".join(chr(b) if 31 < b < 127 else "." for b in answer[3:]))
