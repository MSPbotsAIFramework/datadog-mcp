"""Review notes for this domain's v2 operations (see generated_ops/<domain>.py)."""
# No op in this domain returns a password or key; the AWS role external id is a shared secret, so it is withheld.
DROP_FIELDS: set[str] = {"external_id"}   # response keys that must never be returned (exact names, any case)
SECRET_TOOLS: set[str] = set()  # tools whose answer is a secret in plain text

_P = "datadog_v2_"
_E = {
    "update_cost_account_filters_b8d8a5": "Changes which accounts a cloud cost account includes; the previous filters are overwritten and cannot be restored automatically.",
    "create_custom_allocation_rule_bf0304": "Creates a custom cost allocation rule that changes how costs are attributed; it can be deleted again.",
    "reorder_custom_allocation_rules_442d4a": "Changes the execution order of all custom allocation rules, which changes cost attribution; the old order is not kept.",
    "delete_custom_allocation_rule_238282": "Deletes a custom allocation rule; cannot be undone.",
    "update_custom_allocation_rule_14f7d1": "Changes a custom allocation rule and so cost attribution; the old settings are overwritten and cannot be restored automatically.",
    "create_cost_awscurconfig_d2fe98": "Adds an AWS CUR config (cloud cost account); it can be archived again.",
    "delete_cost_awscurconfig_d123cc": "Archives an AWS CUR config so its costs stop being ingested; cannot be undone from here.",
    "update_cost_awscurconfig_8fcf61": "Changes the status or account filters of an AWS CUR config; the old values are overwritten.",
    "create_cost_azure_ucconfigs_6324db": "Adds an Azure cost config (cloud cost account); it can be archived again.",
    "delete_cost_azure_ucconfig_78a9d9": "Archives an Azure cost config so its costs stop being ingested; cannot be undone from here.",
    "update_cost_azure_ucconfigs_603a64": "Changes the status (active or archived) of an Azure cost config; the old value is overwritten.",
    "upsert_budget_87bc1b": "Creates a budget, or replaces an existing one with the same id; the old budget values are overwritten and cannot be restored.",
    "upsert_custom_forecast_91ae40": "Creates or replaces a budget's custom forecast (an empty list removes it); the old forecast cannot be restored.",
    "delete_budget_bc228d": "Deletes a budget; cannot be undone.",
    "delete_custom_forecast_6702a8": "Deletes a budget's custom forecast; cannot be undone.",
    "upload_custom_costs_file_5d08ea": "Uploads a Custom Costs file; Datadog then adds its costs to cost data. The file can be deleted again.",
    "delete_custom_costs_file_c332cc": "Deletes a Custom Costs file and its costs; cannot be undone.",
    "update_custom_costs_file_b5c1f8": "Marks whether a Custom Costs file holds AI provider costs; Datadog recomputes costs for the covered months. The old flag is overwritten.",
    "create_cost_gcpusage_cost_config_2ff3ce": "Adds a Google Cloud Usage Cost config (cloud cost account); it can be archived again.",
    "delete_cost_gcpusage_cost_config_222cc4": "Archives a Google Cloud Usage Cost config so its costs stop being ingested; cannot be undone from here.",
    "update_cost_gcpusage_cost_config_e76b2b": "Changes the status or CUD metadata export of a Google Cloud Usage Cost config; the old values are overwritten.",
    "delete_cost_tag_description_by_key_76fda6": "Deletes a cost tag key description (all clouds if cloud is omitted); cannot be undone.",
    "upsert_cost_tag_description_by_key_1bb7b3": "Creates or replaces a cost tag key description; the old text is overwritten and cannot be restored.",
    "print_report_8c2770": "Starts a one-off PDF report render of a dashboard; creates a downloadable file and changes no existing data.",
    "delete_report_schedule_828efc": "Deletes a report schedule so no more reports are sent; cannot be undone.",
    "toggle_report_schedule_465b48": "Activates or pauses a report schedule; it can be toggled back.",
    "unassign_seats_user_123930": "Removes product seats from users, who lose access to that product; seats can be assigned again if available.",
    "assign_seats_user_1ce2db": "Assigns product seats to users, which may change billing; seats can be unassigned again.",
}
EFFECTS: dict[str, str] = {_P + k: v for k, v in _E.items()}  # tool name -> what a change does and whether it can be undone
