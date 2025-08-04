from typing import Dict, Optional

_APPROVALS: Dict[str, Dict] = {}

def submit_draft(plan: Dict) -> str:
    pid = plan.get('id') or f"plan-{len(_APPROVALS)+1}"
    _APPROVALS[pid] = {"status": "draft", "plan": plan}
    return pid

def approve(pid: str) -> bool:
    if pid in _APPROVALS:
        _APPROVALS[pid]["status"] = "approved"
        return True
    return False

def reject(pid: str, reason: str) -> bool:
    if pid in _APPROVALS:
        _APPROVALS[pid]["status"] = "rejected"
        _APPROVALS[pid]["reason"] = reason
        return True
    return False

def get(pid: str) -> Optional[Dict]:
    return _APPROVALS.get(pid)
