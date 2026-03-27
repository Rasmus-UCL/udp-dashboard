UDP_PORT = 9000          # Port to listen for incoming UDP packets
WS_PORT = 8765           # WebSocket port for browser clients
HTTP_PORT = 8080         # HTTP port serving the dashboard page
MAX_HISTORY = 100        # Max commands to keep per device in memory

# How to identify a device from a UDP packet:
#   "payload" — parse "DEVICE_ID:COMMAND" from packet content
#   "address" — use (host, port) of the sender as device ID
DEVICE_ID_STRATEGY = "payload"
