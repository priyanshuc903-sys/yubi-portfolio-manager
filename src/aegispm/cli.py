import argparse
from pathlib import Path
from .engine import AccountOrchestrator

def main():
    parser = argparse.ArgumentParser(description="Run the AegisPM multi-account portfolio simulator.")
    parser.add_argument("--days", type=int, default=504)
    parser.add_argument("--accounts", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="outputs")
    parser.add_argument("--assets", default=str(Path(__file__).resolve().parents[2] / "data" / "assets.csv"))
    args = parser.parse_args()
    engine = AccountOrchestrator(args.assets, args.seed, args.output)
    summary = engine.run(args.days, args.accounts)
    print("AegisPM run complete")
    for key, value in summary.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    main()
