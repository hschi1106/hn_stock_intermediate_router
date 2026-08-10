from __future__ import annotations

import base64
import os
import queue
import subprocess
import threading
from dataclasses import dataclass


class BridgeError(RuntimeError):
    pass


@dataclass
class BridgeEvent:
    EventID: int
    ResponseData: str


def _encode(value: object) -> str:
    return base64.b64encode(str(value).encode("utf-8")).decode("ascii")


def _decode(value: str) -> str:
    return base64.b64decode(value).decode("utf-8")


class PowerShellTradeApp:
    def __init__(
        self,
        host: str,
        script: str,
        interop: str,
        trade_das: str = "",
        uid: str = "",
        password: str = "",
        password_type: str = "0",
        startup: bool = True,
        timeout: float = 30.0,
    ):
        for path in (host, script, interop):
            if not os.path.isfile(path):
                raise BridgeError(f"Hua Nan bridge dependency is missing: {path}")
        self.timeout = timeout
        self._condition = threading.Condition()
        self._write_lock = threading.Lock()
        self._responses: dict[str, tuple[str, list[str]]] = {}
        self._events: queue.Queue[BridgeEvent] = queue.Queue()
        self._stderr: list[str] = []
        self._sequence = 0
        self._closed = False
        self._startup: list[str] | None = None
        child_env = os.environ.copy()
        child_env.update(
            HN_BRIDGE_STARTUP="1" if startup else "0",
            HN_BRIDGE_TRADE_DAS=trade_das,
            HN_BRIDGE_UID=uid,
            HN_BRIDGE_PASSWORD=password,
            HN_BRIDGE_PASSWORD_TYPE=password_type,
        )
        self._process = subprocess.Popen(
            [
                host,
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy",
                "Bypass",
                "-STA",
                "-File",
                script,
                "-InteropPath",
                interop,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            creationflags=0,
            env=child_env,
            cwd=os.path.dirname(os.path.abspath(host)),
        )
        threading.Thread(target=self._read_stdout, daemon=True).start()
        threading.Thread(target=self._read_stderr, daemon=True).start()
        with self._condition:
            ready = self._condition.wait_for(
                lambda: self._startup is not None or self._process.poll() is not None,
                timeout=self.timeout,
            )
        if not ready or self._startup is None:
            raise BridgeError("Hua Nan bridge host did not complete startup: " + "; ".join(self._stderr[-3:]))

    def _read_stdout(self) -> None:
        assert self._process.stdout is not None
        try:
            for raw_line in self._process.stdout:
                parts = raw_line.rstrip("\r\n").split("\t")
                if not parts:
                    continue
                if parts[0] == "STARTUP":
                    with self._condition:
                        self._startup = [_decode(value) for value in parts[1:]]
                        self._condition.notify_all()
                    continue
                if parts[0] == "EVENT" and len(parts) >= 3:
                    self._events.put(BridgeEvent(int(parts[1]), _decode(parts[2])))
                    continue
                if parts[0] in {"RESULT", "ERROR"} and len(parts) >= 2:
                    with self._condition:
                        self._responses[parts[1]] = (parts[0], [_decode(value) for value in parts[2:]])
                        self._condition.notify_all()
                    continue
                if parts[0] == "FATAL":
                    self._stderr.append(_decode(parts[1]) if len(parts) > 1 else "bridge host fatal error")
        finally:
            with self._condition:
                self._condition.notify_all()

    def _read_stderr(self) -> None:
        assert self._process.stderr is not None
        for line in self._process.stderr:
            self._stderr.append(line.rstrip())
            if len(self._stderr) > 20:
                self._stderr = self._stderr[-20:]

    def _call(self, method: str, *args: object) -> list[str]:
        if self._closed:
            raise BridgeError("Hua Nan bridge host is closed")
        with self._write_lock:
            self._sequence += 1
            request_id = str(self._sequence)
            line = "\t".join(["CALL", request_id, method, *(_encode(arg) for arg in args)]) + "\n"
            if self._process.poll() is not None:
                raise BridgeError("Hua Nan bridge host exited unexpectedly: " + "; ".join(self._stderr[-3:]))
            assert self._process.stdin is not None
            self._process.stdin.write(line)
            self._process.stdin.flush()

        with self._condition:
            ready = self._condition.wait_for(
                lambda: request_id in self._responses or self._process.poll() is not None,
                timeout=self.timeout,
            )
            if not ready or request_id not in self._responses:
                raise BridgeError(f"Hua Nan bridge call timed out: {method}")
            response_type, values = self._responses.pop(request_id)
        if response_type == "ERROR":
            error_type = values[0] if values else "BridgeError"
            message = values[1] if len(values) > 1 else "unknown bridge error"
            raise BridgeError(f"{error_type}: {message}")
        return values

    def Init(self, trade_das: str):
        if self._startup and len(self._startup) >= 3:
            result = self._startup[:3]
        else:
            result = self._call("INIT", trade_das)
        return int(result[0]), int(result[1]), result[2]

    def Login(self, uid: str, password: str, password_type: str):
        if self._startup and len(self._startup) >= 6:
            result = self._startup[3:6]
        else:
            result = self._call("LOGIN", uid, password, password_type)
        return int(result[0]), int(result[1]), result[2]

    def Connect(self) -> int:
        return int(self._call("CONNECT")[0])

    def Disconnect(self) -> None:
        self._call("DISCONNECT")

    def Logout(self, uid: str) -> None:
        self._call("LOGOUT", uid)

    def Fini(self) -> None:
        self._call("FINI")

    def GetAccountCount(self) -> int:
        return int(self._call("GET_ACCOUNT_COUNT")[0])

    def GetAccount(self, index: int) -> str:
        return self._call("GET_ACCOUNT", index)[0]

    def Stock_NewOrder(self, *args: object) -> str:
        return self._call("STOCK_NEW_ORDER", *args)[0]

    def Stock_ModifyOrder(self, *args: object) -> str:
        return self._call("STOCK_MODIFY_ORDER", *args)[0]

    def Stock_CancelOrder(self, *args: object) -> str:
        return self._call("STOCK_CANCEL_ORDER", *args)[0]

    def Stock_QueryOrder(self, account_id: str, force_query: int) -> str:
        return self._call("STOCK_QUERY_ORDER", account_id, force_query)[0]

    def Stock_QueryMatch(self, account_id: str, force_query: int) -> str:
        return self._call("STOCK_QUERY_MATCH", account_id, force_query)[0]

    def Stock_QueryPosition(self, account_id: str, trade_date: int, force_query: int) -> str:
        return self._call("STOCK_QUERY_POSITION", account_id, trade_date, force_query)[0]

    def MIX_QueryData(self, account_id: str, api: str, params: str) -> str:
        return self._call("MIX_QUERY_DATA", account_id, api, params)[0]

    def DrainEvents(self) -> list[BridgeEvent]:
        # PowerShell's redirected ReadLineAsync can defer the STA message pump
        # while stdin is idle. A local protocol ping wakes the host and lets it
        # run DoEvents before and after dispatching the command.
        if not self._closed and self._process.poll() is None:
            self._call("PING")
        events: list[BridgeEvent] = []
        while True:
            try:
                events.append(self._events.get_nowait())
            except queue.Empty:
                return events

    def Dispose(self) -> None:
        if self._closed:
            return
        try:
            self._call("CLOSE")
        except Exception:
            pass
        self._closed = True
        try:
            self._process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self._process.terminate()
            self._process.wait(timeout=3)

    def ForceTerminate(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            if self._process.stdin is not None:
                self._process.stdin.close()
        except Exception:
            pass
        try:
            if self._process.poll() is None:
                self._process.terminate()
                self._process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            self._process.kill()
            self._process.wait(timeout=1)
        except Exception:
            pass
        finally:
            with self._condition:
                self._condition.notify_all()
