"""Generated tool table, split by product domain."""
SPEC_VERSION = '1.0'
from . import cases_oncall_teams, cost_usage, extra, iam_org, integrations, llm_experiments, misc_devx, observability, rum_replay, security_cloud
OPS = [
    *cases_oncall_teams.OPS,
    *cost_usage.OPS,
    *extra.OPS,
    *iam_org.OPS,
    *integrations.OPS,
    *llm_experiments.OPS,
    *misc_devx.OPS,
    *observability.OPS,
    *rum_replay.OPS,
    *security_cloud.OPS,
]
