"""Review notes for this domain's v2 operations (see generated_ops/<domain>.py)."""
DROP_FIELDS: set[str] = {  # agent config files can hold keys; no tool in this domain returns them
    "configuration_files", "api_key", "app_key", "application_key", "client_token", "access_token", "secret_access_key",
}
SECRET_TOOLS: set[str] = set()  # no operation in this domain returns a secret as its purpose
EFFECTS: dict[str, str] = {'datadog_v2_cancel_fleet_deployment_v2_6efad6': 'Stops pending operations of the deployment; operations already applied are not reverted '
                                                 'and a cancelled deployment cannot be resumed.',
 'datadog_v2_cancel_historical_job': 'Stops the job; a cancelled job cannot be resumed.',
 'datadog_v2_convert_job_result_to_signal': 'Creates a security signal from the job result; the signal cannot be deleted through the API.',
 'datadog_v2_create_awscloud_auth_intake_mapping': 'Create an AWS cloud authentication intake mapping; creates a new item that can later '
                                                   'be removed with the matching delete tool.',
 'datadog_v2_create_awscloud_auth_persona_mapping': 'Create an AWS cloud authentication persona mapping; creates a new item that can later '
                                                    'be removed with the matching delete tool.',
 'datadog_v2_create_ciapp_pipeline_event_4c5601': 'Sends a pipeline event into CI Visibility; sent events cannot be edited or deleted '
                                                  'through the API.',
 'datadog_v2_create_dashboard_list_items_c090d7': 'Adds dashboards to the list; they can be removed again with the delete items tool.',
 'datadog_v2_create_deployment_gate_b96e69': 'Creates a deployment gate that can block deployments; it can be removed with the delete gate '
                                             'tool.',
 'datadog_v2_create_deployment_rule_435af0': 'Creates a rule on the gate that can block deployments; it can be removed with the delete '
                                             'rule tool.',
 'datadog_v2_create_doradeployment_9dea4a': 'Adds a deployment event to DORA metrics; it can be removed with the delete deployment tool.',
 'datadog_v2_create_dorafailure_a447f0': 'Adds an incident event to DORA metrics; it can be removed with the delete incident tool.',
 'datadog_v2_create_fleet_deployment_configure_v2_80f1ac': 'Starts a configuration change on all matching hosts and agents; applied '
                                                           'changes are not rolled back automatically and cannot be undone by this API.',
 'datadog_v2_create_fleet_deployment_upgrade_v2_f63466': 'Starts an Agent upgrade on all matching hosts immediately; the upgrade cannot be '
                                                         'undone by this API.',
 'datadog_v2_create_hamr_org_connection': 'Creates or replaces the High Availability Multi-Region connection of the organization, which '
                                          'affects failover; the previous connection cannot be restored.',
 'datadog_v2_create_or_update_service_definitions_34fb96': 'Creates service definitions or overwrites existing ones; overwritten content '
                                                           'cannot be restored.',
 'datadog_v2_create_powerpack_a13114': 'Create a new powerpack; creates a new item that can later be removed with the matching delete '
                                       'tool.',
 'datadog_v2_create_reference_table_21a524': 'Create reference table; creates a new item that can later be removed with the matching '
                                             'delete tool.',
 'datadog_v2_create_reference_table_upload_9fb6f9': 'Creates an upload session for reference table data; nothing is published until a '
                                                    'table is created or updated with it.',
 'datadog_v2_create_scaresult': 'Submits a dependency list for software composition analysis; the submission cannot be withdrawn.',
 'datadog_v2_create_scorecard_campaign_c59ccf': 'Create a new campaign; creates a new item that can later be removed with the matching '
                                                'delete tool.',
 'datadog_v2_create_scorecard_rule_489910': 'Create a new rule; creates a new item that can later be removed with the matching delete '
                                            'tool.',
 'datadog_v2_create_widget_7aa507': 'Create a widget; creates a new item that can later be removed with the matching delete tool.',
 'datadog_v2_delete_awscloud_auth_intake_mapping': 'Delete an AWS cloud authentication intake mapping; removes it permanently and cannot '
                                                   'be undone.',
 'datadog_v2_delete_awscloud_auth_persona_mapping': 'Delete an AWS cloud authentication persona mapping; removes it permanently and cannot '
                                                    'be undone.',
 'datadog_v2_delete_catalog_entity_2540a2': 'Delete a single entity; removes it permanently and cannot be undone.',
 'datadog_v2_delete_catalog_kind_293c74': 'Delete a single kind; removes it permanently and cannot be undone.',
 'datadog_v2_delete_dashboard_list_items_6486af': 'Removes the given dashboards from the list only; the dashboards stay and can be added '
                                                  'again.',
 'datadog_v2_delete_deployment_gate_08acdf': 'Deletes the gate and its rules permanently; cannot be undone.',
 'datadog_v2_delete_deployment_rule_70dcb9': 'Delete deployment rule; removes it permanently and cannot be undone.',
 'datadog_v2_delete_doradeployment_912339': 'Delete a deployment event; removes it permanently and cannot be undone.',
 'datadog_v2_delete_dorafailure_96bd42': 'Delete an incident event; removes it permanently and cannot be undone.',
 'datadog_v2_delete_historical_job': 'Deletes the job and its results permanently; cannot be undone.',
 'datadog_v2_delete_powerpack_f50707': 'Delete a powerpack; removes it permanently and cannot be undone.',
 'datadog_v2_delete_rows_6ef2c5': 'Deletes the listed rows permanently; cannot be undone.',
 'datadog_v2_delete_scorecard_campaign_bc608a': 'Delete a campaign; removes it permanently and cannot be undone.',
 'datadog_v2_delete_scorecard_rule_4208cb': 'Delete a rule; removes it permanently and cannot be undone.',
 'datadog_v2_delete_service_definition_61d060': 'Delete a single service definition; removes it permanently and cannot be undone.',
 'datadog_v2_delete_table_4941f7': 'Delete table; removes it permanently and cannot be undone.',
 'datadog_v2_delete_test_optimization_service_settings_1dd053': 'Deletes the service settings so it falls back to repository defaults; the '
                                                                'deleted values cannot be restored.',
 'datadog_v2_delete_widget_31108f': 'Soft-deletes the widget; this API offers no restore, so treat it as cannot be undone.',
 'datadog_v2_patch_doradeployment_8074cf': 'Changes the change-failure status of the deployment event; the old status is not kept, but it '
                                           'can be set again.',
 'datadog_v2_patch_doradeployment_by_version_5ea2d2': 'Changes the change-failure status of matching deployment events; the old status is '
                                                      'not kept, but it can be set again.',
 'datadog_v2_run_historical_job': 'Starts a historical detection job that consumes quota and may produce signals; it can be cancelled with '
                                  'the cancel tool.',
 'datadog_v2_trigger_deployment_gates_evaluation_a91506': 'Starts an asynchronous gate evaluation and records its result; the evaluation '
                                                          'cannot be cancelled or deleted.',
 'datadog_v2_update_awscloud_auth_intake_mapping': 'Update an AWS cloud authentication intake mapping; changes the fields sent, the old '
                                                   'values are not kept and cannot be restored by this API.',
 'datadog_v2_update_ciapp_git_hub_account_d31e80': 'Enables or disables CI Visibility for the account or repository; it can be switched '
                                                   'back.',
 'datadog_v2_update_dashboard_list_items_33b88a': 'Replaces the dashboards in the list with the ones sent; the previous contents cannot be '
                                                  'restored.',
 'datadog_v2_update_deployment_gate_5aa0d4': 'Update deployment gate; replaces the current values with the ones sent, the old values are '
                                             'not kept and cannot be restored.',
 'datadog_v2_update_deployment_rule_25d68a': 'Update deployment rule; replaces the current values with the ones sent, the old values are '
                                             'not kept and cannot be restored.',
 'datadog_v2_update_flaky_tests_a804e2': 'Changes the state of the listed flaky tests; the previous state is not kept, but it can be set '
                                         'again.',
 'datadog_v2_update_flaky_tests_management_policies_df4bec': 'Update Flaky Tests Management policies; changes the fields sent, the old '
                                                             'values are not kept and cannot be restored by this API.',
 'datadog_v2_update_powerpack_4eaa82': 'Update a powerpack; changes the fields sent, the old values are not kept and cannot be restored by '
                                       'this API.',
 'datadog_v2_update_reference_table_567584': 'Update reference table; changes the fields sent, the old values are not kept and cannot be '
                                             'restored by this API.',
 'datadog_v2_update_scorecard_campaign_aae0ab': 'Update a campaign; replaces the current values with the ones sent, the old values are not '
                                                'kept and cannot be restored.',
 'datadog_v2_update_scorecard_outcomes_ea80f7': 'Sets rule outcomes in a batch, replacing the previous outcomes; previous values cannot be '
                                                'restored.',
 'datadog_v2_update_scorecard_rule_5ea826': 'Update an existing scorecard rule; replaces the current values with the ones sent, the old '
                                            'values are not kept and cannot be restored.',
 'datadog_v2_update_test_optimization_service_settings_276a53': 'Update Test Optimization service settings; changes the fields sent, the '
                                                                'old values are not kept and cannot be restored by this API.',
 'datadog_v2_update_widget_6d877c': 'Update a widget; replaces the current values with the ones sent, the old values are not kept and '
                                    'cannot be restored.',
 'datadog_v2_upsert_catalog_entity_381bc7': 'Creates entities or overwrites existing ones with the same identity; overwritten content '
                                            'cannot be restored.',
 'datadog_v2_upsert_catalog_kind_068d7b': 'Creates kinds or overwrites existing ones; overwritten content cannot be restored.',
 'datadog_v2_upsert_rows_84e2a6': 'Creates rows or overwrites rows with the same primary key; overwritten values cannot be restored.'}
