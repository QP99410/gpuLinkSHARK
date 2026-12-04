# gpuLinkSHARK (Prototype)

Minimal optimal-path prototype for linking commit messages to same-repository GitHub Issues and Pull Requests using a System 1 decision model (`Cloudflare/clef` or `Cloudflare/clef-flash`) via `/v1/systemone`.

## Assumptions (Optimal Path)

Any deviation from these assumptions raises an explicit exception rather than falling back:
- Python >= 3.10.
- Exactly one `Project`, one `VCSSystem`, and one GitHub `IssueSystem` (`github` in URL with a valid `owner/repo` slug).
- Every `Commit` has a non-null `message`.
- Every `Issue` has a unique, non-empty `external_id`.
- Commits with $>64$ candidate numbers are automatically chunked into 64-question Clef requests.
- The Clef `/v1/systemone` endpoint is reachable and returns valid `choice` answers with `probabilities`.

## Usage

### Local / Direct Execution (on a GPU node with Clef running)

```bash
python3 -m gpulinkshark.main \
  -U "$DB_USER" -P "$DB_PW" -DB "$DB_NAME" -H "$DB_HOST" -p "$DB_PORT" -a admin \
  --project-name my-project \
  --clef-url http://127.0.0.1:30000/v1/systemone \
  --clef-model Cloudflare/clef-flash \
  --threshold 0.7
```

### Manual Push to Slurm (`--push-to-slurm`)

Submits an `sbatch` GPU job that starts `sglang serve` on the Slurm GPU node and connects back to MongoDB on `"$DB_HOST"` (loopback `db-hostname` values are rejected):

```bash
python3 -m gpulinkshark.main \
  -U "$DB_USER" -P "$DB_PW" -DB "$DB_NAME" -H "$DB_HOST" -p "$DB_PORT" -a admin \
  --project-name my-project \
  --push-to-slurm \
  --slurm-partition short \
  --slurm-gres gpu:1 \
  --slurm-constraint "nvidiagpu&gpumem.24gib" \
  --limit 20 \
  --dry-run
```

Pass `--slurm-ssh-host <login-node>` if `sbatch` is not available directly on the submitting host.

### serverSHARK Plugin Packaging

`plugin_packaging/` contains `info.json`, `schema.json`, `install.sh`, `execute.sh`, and `build_plugin.sh` to build `gpuLinkSHARK_plugin.tar` for `serverSHARK` orchestration.

When executing `gpuLinkSHARK` in `serverSHARK`, these SLURM resource parameters are pre-configured from `plugin_packaging/info.json` (and can be overridden in the execution form):
- **Job queue:** `gpu` (or `short` for runs under `1:00:00`)
- **Cores per job:** `2`
- **Time limit:** `04:00:00`
- **Memory:** `32G`
- **GRES:** `gpu:1`
- **Constraint:** `nvidiagpu&gpumem.24gib`
