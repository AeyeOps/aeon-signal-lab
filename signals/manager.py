from typing import Dict, Any, List
import importlib
import random
import time
import threading
from .provider import list_generators, get

class GeneratorManager:
    def __init__(self, modules: List[str] | None = None, seed: int = 42):
        self.seed = seed
        random.seed(seed)
        self._discover(modules or ["signals.orders", "signals.tanks", "signals.vehicles"]) 
        self._configured: Dict[str, Dict[str, Any]] = {}
        self.timebase_seconds = 60
        self.start_epoch = int(time.time())
        self._session_running = False
        self._session_thread: threading.Thread | None = None
        self._step = 0
        self._plc_provider = None

    def _discover(self, modules: List[str]) -> None:
        for m in modules:
            try:
                importlib.import_module(m)
            except Exception:
                pass

    def capabilities(self) -> Dict[str, List[str]]:
        return {name: get(name).capabilities() for name in list_generators()}

    def defaults(self) -> Dict[str, Dict[str, Any]]:
        return {name: get(name).default_config() for name in list_generators()}

    def configure(self, cfg: Dict[str, Dict[str, Any]]) -> None:
        for name, conf in cfg.items():
            if name in list_generators():
                get(name).configure(conf)
                self._configured[name] = conf

    def tick(self, step: int) -> Dict[str, Any]:
        t = step * self.timebase_seconds
        patch: Dict[str, Any] = {}
        for name in list_generators():
            gen = get(name)
            out = gen.sample(t)
            for k, v in out.items():
                if k not in patch:
                    patch[k] = []
                patch[k].extend(v)
        patch["meta"] = {"t": t, "step": step}
        self._step = step
        return patch

    def _run_loop(self, period_sec: int, sink=None) -> None:
        while self._session_running:
            patch = self.tick(self._step + 1)
            if sink:
                try:
                    sink(patch)
                except Exception:
                    pass
            time.sleep(period_sec)

    def start_session(self, period_sec: int = 1, sink=None) -> Dict[str, Any]:
        if self._session_running:
            return {"running": True, "step": self._step}
        self._session_running = True
        self._session_thread = threading.Thread(target=self._run_loop, args=(period_sec, sink), daemon=True)
        self._session_thread.start()
        return {"running": True, "step": self._step}

    def stop_session(self) -> Dict[str, Any]:
        self._session_running = False
        th = self._session_thread
        if th and th.is_alive():
            th.join(timeout=0.1)
        self._session_thread = None
        return {"running": False, "step": self._step}

    def hot_reload(self, cfg: Dict[str, Any]) -> Dict[str, Any]:
        self.configure(cfg)
        return {"ok": True, "applied": list(cfg.keys())}
