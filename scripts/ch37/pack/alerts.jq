# Suricata's alerts from eve.json, oldest first, two lines each.
map(select(.event_type == "alert")) | sort_by(.timestamp)[]
| "\(.timestamp[11:19]) \(.src_ip) -> \(.dest_ip):\(.dest_port)\n"
  + "         \(.alert.signature_id) \(.alert.signature)"
