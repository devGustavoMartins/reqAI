"""Executa o corpus sintético pela API e grava as evidências brutas."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, sleep
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent


def request(base, endpoint, payload=None):
    if payload is not None:
        payload = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = Request(base.rstrip("/") + endpoint, data=payload,
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=15) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--saida", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=630, help="Segundos por caso")
    args = parser.parse_args()
    if args.saida.exists():
        parser.error("Escolha um arquivo de saída novo.")
    health = request(args.url, "/api/health")
    cases = json.loads((ROOT / "casos.json").read_text(encoding="utf-8"))
    evidence = {"started_at": datetime.now(timezone.utc).isoformat(),
                "health": health, "runs": []}
    with args.saida.open("x", encoding="utf-8") as target:
        for case in cases:
            created = request(args.url, "/api/analyses",
                              {key: case[key] for key in ("project_name", "description")})
            deadline = monotonic() + args.timeout
            endpoint = f"/api/analyses/{created['id']}"
            while True:
                row = request(args.url, endpoint)
                if row["status"] != "PROCESSANDO" or monotonic() >= deadline:
                    break
                sleep(0.75)
            evidence["runs"].append({"case": case["id"], "status": row["status"],
                                     "duration_seconds": row.get("duration_seconds"),
                                     "error": row.get("error"),
                                     "metrics": row.get("metrics"), "result": row.get("result")})
            print(case["id"], row["status"], row.get("duration_seconds"), flush=True)
        json.dump(evidence, target, ensure_ascii=False, indent=2)
        target.write("\n")
    return 0 if all(run["status"] == "AGUARDANDO_REVISAO" for run in evidence["runs"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
