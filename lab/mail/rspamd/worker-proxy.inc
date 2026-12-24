bind_socket = "127.0.0.1:11332";
upstream "local" { default = yes; self_scan = yes; }
reject_message = "Refused by Corvane mail rules";
