"""Configuration and validation for gpuLinkSHARK."""

from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Config:
    """Validated runtime configuration for gpuLinkSHARK."""

    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_database: str
    db_authentication: str
    ssl_enabled: bool
    project_name: str
    clef_url: str
    clef_model: str
    threshold: float
    request_timeout_s: float
    log_level: str
    wait_for_clef_s: float = 0.0
    limit: int | None = None
    dry_run: bool = False
    dry_run_jsonl: str | None = None

    def __post_init__(self) -> None:
        if not self.project_name.strip():
            raise ValueError("project_name must not be empty")
        if not self.clef_url.startswith(("http://", "https://")):
            raise ValueError(f"clef_url must be an http(s) URL, got: {self.clef_url!r}")
        if not self.clef_model.strip():
            raise ValueError("clef_model must not be empty")
        if not 0.0 < self.threshold <= 1.0:
            raise ValueError(f"threshold must be in (0.0, 1.0], got: {self.threshold}")
        if self.request_timeout_s <= 0.0:
            raise ValueError(f"request_timeout_s must be > 0, got: {self.request_timeout_s}")
        if self.wait_for_clef_s < 0.0:
            raise ValueError(f"wait_for_clef_s must be >= 0, got: {self.wait_for_clef_s}")
        if self.limit is not None and self.limit <= 0:
            raise ValueError(f"limit must be > 0, got: {self.limit}")
        if self.dry_run_jsonl is not None and not self.dry_run_jsonl.strip():
            raise ValueError("dry_run_jsonl must not be empty when set")

    @classmethod
    def from_args(cls, args: argparse.Namespace) -> Config:
        """Build and validate Config from parsed CLI arguments."""
        return cls(
            db_host=args.db_hostname,
            db_port=args.db_port,
            db_user=args.db_user,
            db_password=args.db_password,
            db_database=args.db_database,
            db_authentication=args.db_authentication,
            ssl_enabled=bool(args.ssl),
            project_name=args.project_name,
            clef_url=args.clef_url,
            clef_model=args.clef_model,
            threshold=args.threshold,
            request_timeout_s=args.request_timeout_s,
            log_level=args.log_level,
            wait_for_clef_s=args.wait_for_clef_s,
            limit=args.limit,
            dry_run=bool(args.dry_run),
            dry_run_jsonl=args.dry_run_jsonl,
        )
