"""CLI entry point for gpuLinkSHARK."""

from __future__ import annotations

import logging
from importlib.metadata import PackageNotFoundError, version

from pycoshark.utils import get_base_argparser

from gpulinkshark.config import Config
from gpulinkshark.linker import GpuLinkSHARK
from gpulinkshark.slurm import (
    DEFAULT_SLURM_IMAGE,
    SlurmConfig,
    monitor_slurm_job,
    parse_sbatch_job_id,
    submit_to_slurm,
)


def _package_version() -> str:
    try:
        return version("gpuLinkSHARK")
    except PackageNotFoundError:
        return "0.1.6"


def main() -> None:
    parser = get_base_argparser("Link commits to GitHub Issues/PRs using Cloudflare Clef.", _package_version())
    parser.add_argument("-n", "--project-name", required=True, help="Name of the SmartSHARK project.")
    parser.add_argument(
        "--clef-url",
        default="http://localhost:30000/v1/systemone",
        help="Clef /v1/systemone endpoint URL.",
    )
    parser.add_argument(
        "--clef-model",
        default="Cloudflare/clef-flash",
        help="Model identifier sent to /v1/systemone.",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.7,
        help="Minimum noul probability required to link.",
    )
    parser.add_argument(
        "--request-timeout-s",
        type=float,
        default=30.0,
        help="HTTP timeout in seconds for Clef requests.",
    )
    parser.add_argument(
        "--wait-for-clef-s",
        type=float,
        default=0.0,
        help="Seconds to wait for Clef /health before starting (0 = do not wait).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of commits to process (for trial runs).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Log predicted links without writing to MongoDB.",
    )
    parser.add_argument(
        "--dry-run-jsonl",
        default=None,
        help="Optional JSONL path to record per-commit Clef decisions.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"),
        help="Logging level.",
    )
    parser.add_argument(
        "--push-to-slurm",
        action="store_true",
        help="Submit gpuLinkSHARK as an sbatch GPU job instead of running locally.",
    )
    parser.add_argument("--slurm-partition", default="", help="Slurm partition (required with --push-to-slurm).")
    parser.add_argument("--slurm-gres", default="gpu:1", help="Slurm GRES specification (default: gpu:1).")
    parser.add_argument(
        "--slurm-constraint",
        default="nvidiagpu&gpumem.24gib",
        help="Slurm node feature constraint (default: nvidiagpu&gpumem.24gib).",
    )
    parser.add_argument("--slurm-time", default="04:00:00", help="Slurm wall-time limit (default: 04:00:00).")
    parser.add_argument("--slurm-mem", default="96G", help="Slurm memory request (default: 96G).")
    parser.add_argument("--slurm-cpus", type=int, default=8, help="Slurm CPUs per task (default: 8).")
    parser.add_argument("--slurm-sbatch-bin", default="sbatch", help="Path to sbatch binary.")
    parser.add_argument("--slurm-ssh-host", default=None, help="Optional SSH host for sbatch submission.")
    parser.add_argument(
        "--slurm-log-dir",
        default="/shared/%u/slurm_logs",
        help="Directory for Slurm stdout/stderr logs (default: /shared/%%u/slurm_logs).",
    )
    parser.add_argument("--slurm-clef-port", type=int, default=30000, help="Local Clef port on the GPU node.")
    parser.add_argument(
        "--slurm-image",
        default=DEFAULT_SLURM_IMAGE,
        help=f"Container image for gpuLinkSHARK on Slurm (default: {DEFAULT_SLURM_IMAGE}).",
    )
    parser.add_argument(
        "--no-slurm-follow",
        action="store_true",
        help="Exit immediately after sbatch submission instead of monitoring the job.",
    )

    args = parser.parse_args()
    cfg = Config.from_args(args)

    logging.basicConfig(
        level=getattr(logging, cfg.log_level),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    if args.push_to_slurm:
        slurm_cfg = SlurmConfig(
            partition=args.slurm_partition,
            gres=args.slurm_gres,
            constraint=args.slurm_constraint,
            time_limit=args.slurm_time,
            mem=args.slurm_mem,
            cpus_per_task=args.slurm_cpus,
            sbatch_bin=args.slurm_sbatch_bin,
            ssh_host=args.slurm_ssh_host,
            log_dir=args.slurm_log_dir,
            clef_port=args.slurm_clef_port,
            image=args.slurm_image,
            follow=not args.no_slurm_follow,
        )
        result = submit_to_slurm(cfg, slurm_cfg)
        log = logging.getLogger("gpulinkshark")
        log.info("Slurm submission succeeded: %s", result)
        if slurm_cfg.follow:
            job_id = parse_sbatch_job_id(result)
            try:
                monitor_slurm_job(job_id, cfg.project_name, slurm_cfg)
            except KeyboardInterrupt:
                log.warning("Detached from monitoring; job %s is still running (cancel with: scancel %s)", job_id, job_id)
        return

    GpuLinkSHARK(cfg).run()


if __name__ == "__main__":
    main()
