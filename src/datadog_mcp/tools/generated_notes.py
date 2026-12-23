"""Vendor settings for the v1 generated tools."""
# response keys that must never be returned (exact names, any case); SECRET_TOOLS skip this rule
DROP_FIELDS: set[str] = {
    "api_key", "application_key",                    # keys returned when a child org is created
    "client_secret", "clientsecret",                 # Azure app secret, Synthetics OAuth client secret
    "secretkey", "sessiontoken", "secret_access_key", "private_key", "private_key_id",
    "secrets", "secret", "password", "basicauth", "certificate",   # Synthetics private location / test credentials
    "service_key",                                   # PagerDuty service key
    "headers", "authorization", "token", "client_token", "key", "app_key", "access_token",
    "custom_headers",                                # webhook headers often carry an Authorization value
    "public_url", "share_token", "deleted_public_dashboard_token",  # access links / tokens of shared dashboards
}
MASKED = ("secure", "value")   # a variable flagged secure keeps its value hidden
# tools whose answer is a secret in plain text (all restricted_read or high_risk)
SECRET_TOOLS: set[str] = {
    "datadog_create_child_org",                      # api_key.key and application_key.hash of the new org
    "datadog_create_private_location",               # authentication id/key and decryption key of the location
    "datadog_create_public_dashboard",               # token and public_url of the shared dashboard
    "datadog_get_public_dashboard",
    "datadog_update_public_dashboard",
    "datadog_get_pager_duty_integration_service",    # service_key
}
UNTESTED = True
# a read sent as POST behaves like a read (retried on 429, empty 200 is not an error)
READ_POST_KWARGS = {"read_only": True}
# (size parameter, page parameter) pairs: Datadog uses page[size]/page[number], page[limit]/page[offset], page[size]/page[cursor]
PAGING_PARAMS = (
    ("page_size", "page_number"), ("page_limit", "page_offset"), ("page_size", "page_cursor"), ("page_limit", "page_cursor"),
    ("page_size", "page_token"), ("page_size", "page_after"), ("page_size", "page_continuation_token"),
    ("per_page", "page"), ("page_size", "page"), ("limit", "offset"), ("limit", "cursor"), ("limit", "page"),
    ("size", "page"), ("size", "cursor"), ("max", "page"),
)

def _e(*names, text):
    return {f"datadog_{n}": text for n in names}

# tool name -> what a change does and whether it can be undone
EFFECTS: dict[str, str] = {
    **_e("submit_service_check", text="Records service check statuses; submitted points cannot be removed."),
    **_e("submit_metrics", "submit_distribution_points", text="Adds metric data points; submitted points cannot be removed."),
    "datadog_delete_dashboards": "Deletes the listed dashboards (moved to the trash; they can be restored with datadog_restore_dashboards).",
    "datadog_restore_dashboards": "Restores the listed deleted dashboards.",
    "datadog_create_dashboard": "Creates a new dashboard; it can be deleted again.",
    "datadog_delete_dashboard": "Deletes the dashboard (moved to the trash; it can be restored with datadog_restore_dashboards).",
    "datadog_update_dashboard": "Replaces the whole dashboard definition; the previous version cannot be restored through this API.",
    "datadog_create_dashboard_list": "Creates a new dashboard list.",
    "datadog_update_dashboard_list": "Renames the dashboard list; the old name cannot be restored through this API.",
    "datadog_delete_dashboard_list": "Deletes the dashboard list permanently; cannot be undone.",
    "datadog_create_public_dashboard": "Makes a dashboard readable by anyone with the returned link; the share can be revoked by deleting it.",
    "datadog_update_public_dashboard": "Changes who can open the shared dashboard and for how long; the old settings cannot be restored through this API.",
    "datadog_delete_public_dashboard": "Stops sharing the dashboard; the old link stops working and cannot be restored.",
    "datadog_send_public_dashboard_invitation": "Emails invitations to open a shared dashboard and adds the invitees; sent emails cannot be recalled.",
    "datadog_delete_public_dashboard_invitation": "Removes invitees from a shared dashboard; they lose access, cannot be undone.",
    "datadog_get_graph_snapshot": "Creates a graph snapshot image and uploads it to Datadog storage under a link that anyone can open.",
    "datadog_mute_host": "Mutes the host, which creates a downtime that silences its monitor alerts; it can be unmuted.",
    "datadog_unmute_host": "Unmutes the host so its monitors alert again.",
    "datadog_create_azure_integration": "Adds an Azure account to the integration configuration; it can be deleted again.",
    "datadog_update_azure_integration": "Overwrites the settings of the Azure account; the old values cannot be restored.",
    "datadog_update_azure_host_filters": "Replaces the host filters of the Azure account; the old filters cannot be restored.",
    "datadog_delete_azure_integration": "Removes the Azure account from the integration; metrics collection stops, cannot be undone.",
    "datadog_create_pager_duty_integration_service": "Adds a PagerDuty service to the integration.",
    "datadog_update_pager_duty_integration_service": "Replaces the service key of the PagerDuty service; the old key cannot be restored.",
    "datadog_delete_pager_duty_integration_service": "Removes the PagerDuty service from the integration; cannot be undone.",
    "datadog_create_slack_integration_channel": "Adds a Slack channel to the account's integration.",
    "datadog_update_slack_integration_channel": "Changes the display settings of the Slack channel; old values cannot be restored.",
    "datadog_remove_slack_integration_channel": "Removes the Slack channel from the integration; cannot be undone.",
    "datadog_create_webhooks_integration_custom_variable": "Creates a webhook custom variable; a secret value cannot be read back.",
    "datadog_update_webhooks_integration_custom_variable": "Overwrites the custom variable; the old value cannot be restored.",
    "datadog_delete_webhooks_integration_custom_variable": "Deletes the custom variable; webhooks using it may fail; cannot be undone.",
    "datadog_create_webhooks_integration": "Creates a webhook that monitors can call.",
    "datadog_update_webhooks_integration": "Overwrites the webhook (URL, payload, headers); the old values cannot be restored.",
    "datadog_delete_webhooks_integration": "Deletes the webhook; notifications that use it fail; cannot be undone.",
    "datadog_update_logs_index_order": "Changes the order in which log indexes are matched; it can be set back.",
    "datadog_create_logs_index": "Creates a log index; it can be deleted again.",
    "datadog_update_logs_index": "Replaces the index configuration (filters, retention, limits); the old settings cannot be restored.",
    "datadog_delete_logs_index": "Deletes the log index; the vendor documents it as irreversible and its stored logs are lost, cannot be undone.",
    "datadog_update_logs_pipeline_order": "Changes the order in which log pipelines run, which changes how logs are processed; it can be set back.",
    "datadog_create_logs_pipeline": "Creates a log pipeline that processes incoming logs.",
    "datadog_update_logs_pipeline": "Replaces the pipeline configuration; the old processors cannot be restored.",
    "datadog_delete_logs_pipeline": "Deletes the log pipeline; cannot be undone.",
    "datadog_update_metric_metadata": "Overwrites the metric's type, unit and description; the old values cannot be restored.",
    "datadog_create_monitor": "Creates a monitor that starts evaluating and may notify; it can be deleted again.",
    "datadog_update_monitor": "Overwrites the monitor configuration; the old version cannot be restored through this API.",
    "datadog_delete_monitor": "Deletes the monitor; cannot be undone.",
    "datadog_create_notebook": "Creates a notebook.",
    "datadog_update_notebook": "Replaces the notebook content; the old version cannot be restored through this API.",
    "datadog_delete_notebook": "Deletes the notebook; cannot be undone.",
    "datadog_create_child_org": "Creates a child organization and returns its API and application keys; it cannot be deleted through this API.",
    "datadog_update_org": "Changes the organization settings (name, SAML options); the old values cannot be restored.",
    "datadog_downgrade_org": "Downgrades the child organization's subscription; cannot be undone through this API.",
    "datadog_add_security_monitoring_signal_to_incident": "Links a security signal to an incident; the link cannot be removed through this API.",
    "datadog_create_slo": "Creates a service level objective.",
    "datadog_update_slo": "Replaces the SLO definition; the old version cannot be restored through this API.",
    "datadog_delete_slo": "Deletes the SLO; cannot be undone.",
    "datadog_delete_slotimeframe_in_bulk": "Deletes SLO time frames, or whole SLOs when no time frame remains; cannot be undone.",
    "datadog_create_slocorrection": "Creates an SLO correction that excludes a time period from the SLO calculation.",
    "datadog_update_slocorrection": "Changes the SLO correction; the old values cannot be restored.",
    "datadog_delete_slocorrection": "Deletes the SLO correction, so the period counts again; cannot be undone.",
    "datadog_create_private_location": "Creates a Synthetics private location and returns its one-time credentials.",
    "datadog_update_private_location": "Overwrites the private location settings; the old values cannot be restored.",
    "datadog_delete_private_location": "Deletes the private location; tests assigned to it stop running; cannot be undone.",
    "datadog_create_synthetics_apitest": "Creates a Synthetic API test that runs on its schedule.",
    "datadog_create_synthetics_browser_test": "Creates a Synthetic browser test that runs on its schedule.",
    "datadog_create_synthetics_mobile_test": "Creates a Synthetic mobile test that runs on its schedule.",
    "datadog_update_apitest": "Replaces the API test configuration; the old version cannot be restored through this API.",
    "datadog_update_browser_test": "Replaces the browser test configuration; the old version cannot be restored through this API.",
    "datadog_update_mobile_test": "Replaces the mobile test configuration; the old version cannot be restored through this API.",
    "datadog_patch_test": "Changes parts of the Synthetic test; the old values cannot be restored through this API.",
    "datadog_update_test_pause_status": "Pauses or resumes the scheduled runs of a Synthetic test; it can be set back.",
    "datadog_delete_tests": "Deletes Synthetic tests and their results; cannot be undone.",
    "datadog_trigger_tests": "Starts on-demand Synthetic test runs, which consume Synthetics usage and may call the systems under test; a run cannot be cancelled.",
    "datadog_trigger_citests": "Starts Synthetic test runs from CI, which consume Synthetics usage and may call the systems under test; a run cannot be cancelled.",
    "datadog_create_global_variable": "Creates a Synthetics global variable.",
    "datadog_edit_global_variable": "Overwrites the global variable; the old value cannot be restored.",
    "datadog_delete_global_variable": "Deletes the global variable; tests using it fail; cannot be undone.",
    "datadog_create_host_tags": "Adds tags to the host; existing tags stay and the added ones can be deleted.",
    "datadog_update_host_tags": "Replaces all tags of the host for the given source; the old tags cannot be restored.",
    "datadog_delete_host_tags": "Removes the host's tags for the given source; cannot be undone.",
    "datadog_create_user": "Creates a user and sends an invitation email; the user can be disabled again.",
    "datadog_update_user": "Changes the user's name, email, role or status; the old values cannot be restored.",
    "datadog_disable_user": "Disables the user so they can no longer log in; the user can be re-enabled by an update.",
    "datadog_upload_id_pfor_org": "Replaces the SAML identity provider metadata of the org; wrong metadata can lock users out of SAML login, and the previous metadata cannot be restored automatically.",
}
