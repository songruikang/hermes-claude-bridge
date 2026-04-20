"""CLI entry point: python executor/run.py <task-id> [--hermes-root <path>]"""
import argparse
import os
import sys

# Allow running as script from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from executor.task_handler import handle_task


def main():
    parser = argparse.ArgumentParser(description="Execute a Hermes task via Claude Code")
    parser.add_argument("task_id", help="Task ID (e.g. task-001)")
    parser.add_argument(
        "--hermes-root",
        default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        help="Hermes root directory (default: parent of executor/)",
    )
    args = parser.parse_args()

    task_file = os.path.join(args.hermes_root, ".hermes", "tasks", f"{args.task_id}.json")
    if not os.path.exists(task_file):
        print(f"Task file not found: {task_file}", file=sys.stderr)
        sys.exit(1)

    print(f"Executing task: {args.task_id}")
    handle_task(task_id=args.task_id, hermes_root=args.hermes_root)
    print(f"Task completed. Results written to: {task_file}")


if __name__ == "__main__":
    main()
