from enum import Enum


class AgentState(str, Enum):
    RECEIVED = "received"
    GUARD_IN = "guard_in"
    LOAD_MEMORY = "load_memory"
    ROUTE = "route"
    PLAN = "plan"
    EXECUTE = "execute"
    HANDOFF = "handoff"
    GROUND = "ground"
    GUARD_OUT = "guard_out"
    PERSIST = "persist"
    DONE = "done"
    BLOCKED = "blocked"
    FAILED = "failed"
