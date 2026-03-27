from collections import defaultdict, deque
from datetime import datetime, timezone
from config import MAX_HISTORY


class DeviceStore:
    def __init__(self):
        self._devices: dict[str, deque] = defaultdict(lambda: deque(maxlen=MAX_HISTORY))

    def append(self, device_id: str, command: str, source_addr: tuple) -> dict:
        entry = {
            "command": command,
            "source": f"{source_addr[0]}:{source_addr[1]}",
            "ts": datetime.now(timezone.utc).isoformat(),
        }
        self._devices[device_id].appendleft(entry)
        return entry

    def snapshot(self) -> dict:
        return {
            device_id: list(history)
            for device_id, history in self._devices.items()
        }

    def device_ids(self) -> list[str]:
        return list(self._devices.keys())
