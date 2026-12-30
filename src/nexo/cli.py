from __future__ import annotations

import argparse
import json

from nexo.agents.orchestrator import Orchestrator
from nexo.auth import principal_from_token
from nexo.evals.runner import run_evals


def main() -> None:
    parser = argparse.ArgumentParser(description="Nexo Agent Lab")
    parser.add_argument("message", nargs="?", help="Consulta")
    parser.add_argument("--token", default="demo-analyst")
    parser.add_argument("--evals", action="store_true")
    args = parser.parse_args()
    orch = Orchestrator()
    if args.evals:
        print(json.dumps(run_evals(orch), ensure_ascii=False, indent=2))
        return
    if not args.message:
        parser.error("pasa una consulta o --evals")
    response = orch.run(args.message, principal_from_token(args.token))
    print(json.dumps(response.model_dump(mode="json"), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
