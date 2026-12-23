"""Review notes for this domain's v2 operations (see generated_ops/<domain>.py)."""
# No response of this domain is meant to carry a credential; these keys are withheld in case one appears.
DROP_FIELDS: set[str] = {"password", "api_key", "application_key", "app_key", "client_token", "client_secret", "secret",
                         "private_key", "access_token", "refresh_token", "signing_secret", "webhook_secret"}  # response keys that must never be returned (exact names, any case)
SECRET_TOOLS: set[str] = set()  # tools whose answer is a secret in plain text
EFFECTS: dict[str, str] = {'datadog_v2_attach_case_d0954b': 'Links findings to an existing case; detach them to undo.',
 'datadog_v2_attach_jira_issue_eef5d9': 'Links findings to an existing Jira issue; detach the case to undo.',
 'datadog_v2_attach_linear_issue_e0198e': 'Links findings to an existing Linear issue; detach the case to undo.',
 'datadog_v2_attach_service_now_ticket_d93bf6': 'Links findings to an existing ServiceNow ticket; detach the case to '
                                                'undo.',
 'datadog_v2_batch_record_security_monitoring_rule_hygiene_a83080': 'Records MUTED or ACK hygiene actions on many '
                                                                    'rules, changing their health status; record a new '
                                                                    'action to override.',
 'datadog_v2_bulk_delete_security_monitoring_rules_df46cf': 'Deletes many detection rules at once; deleted rules '
                                                            'cannot be restored.',
 'datadog_v2_bulk_edit_security_monitoring_signals_assigne_32512f': 'Changes the assignee of many signals at once; set '
                                                                    'the old assignees again to undo.',
 'datadog_v2_bulk_edit_security_monitoring_signals_cb0639': 'Changes the triage state or assignee of many signals at '
                                                            'once; set the old values again to undo.',
 'datadog_v2_bulk_edit_security_monitoring_signals_state_9f5f32': 'Changes the triage state of many signals at once; '
                                                                  'set the old states again to undo.',
 'datadog_v2_create_application_security_waf_custom_rule_e987ff': 'Creates a new WAF custom rule; delete it to undo.',
 'datadog_v2_create_application_security_waf_exclusion_fil_3db30d': 'Creates a new WAF exclusion filter; delete it to '
                                                                    'undo.',
 'datadog_v2_create_application_security_waf_policy_ea6bf5': 'Creates a new WAF Policy; delete it to undo.',
 'datadog_v2_create_aws_on_demand_task_cf436d': 'Starts an Agentless on-demand scan of one AWS resource; a started '
                                                'scan cannot be cancelled with this tool.',
 'datadog_v2_create_aws_scan_options_e446d5': 'Creates a new AWS scan options; delete it to undo.',
 'datadog_v2_create_azure_scan_options_9c2c59': 'Creates a new Azure scan options; delete it to undo.',
 'datadog_v2_create_cases_dd7f05': 'Creates new cases for findings; a created case cannot be deleted with this tool.',
 'datadog_v2_create_csmthreats_agent_policy_9b50e4': 'Creates a new Workload Protection policy; delete it to undo.',
 'datadog_v2_create_csmthreats_agent_rule_3d23ca': 'Creates a new Workload Protection agent rule; delete it to undo.',
 'datadog_v2_create_custom_framework_edd4c9': 'Creates a new custom framework; delete it to undo.',
 'datadog_v2_create_gcp_scan_options_952a51': 'Creates a new GCP scan options; delete it to undo.',
 'datadog_v2_create_io_ctriage_state': 'Creates or updates the triage state of an indicator; the previous state is '
                                       'kept only in triage history.',
 'datadog_v2_create_jira_issues_f3aaf9': 'Creates Jira issues and Datadog cases for findings; created issues are not '
                                         'deleted automatically (cannot be undone here).',
 'datadog_v2_create_linear_issues_3286af': 'Creates Linear issues and Datadog cases for findings; created issues are '
                                           'not deleted automatically (cannot be undone here).',
 'datadog_v2_create_scanning_group_38e052': 'Creates a new Scanning Group; delete it to undo.',
 'datadog_v2_create_scanning_rule_a349ef': 'Creates a new Scanning Rule; delete it to undo.',
 'datadog_v2_create_security_agent_investigation_da1c29': 'Starts an AI investigation of a signal (or returns the '
                                                          'existing one); it uses Datadog resources and cannot be '
                                                          'cancelled.',
 'datadog_v2_create_security_filter_6f0275': 'Creates a new security filter; delete it to undo.',
 'datadog_v2_create_security_monitoring_critical_asset_3c0bc1': 'Creates a new critical asset; delete it to undo.',
 'datadog_v2_create_security_monitoring_rule_4bcdac': 'Creates a new detection rule; delete it to undo.',
 'datadog_v2_create_security_monitoring_suppression_ca17b9': 'Creates a new suppression rule; delete it to undo.',
 'datadog_v2_create_service_now_tickets_228c81': 'Creates ServiceNow tickets and Datadog cases for findings; created '
                                                 'tickets are not deleted automatically (cannot be undone here).',
 'datadog_v2_create_signal_notification_rule_0536ec': 'Creates a new signal-based notification rule; delete it to '
                                                      'undo.',
 'datadog_v2_create_vulnerability_notification_rule_5e73a7': 'Creates a new vulnerability-based notification rule; '
                                                             'delete it to undo.',
 'datadog_v2_delete_application_security_waf_custom_rule_c025b9': 'Deletes the WAF Custom Rule; cannot be undone.',
 'datadog_v2_delete_application_security_waf_exclusion_fil_ce8546': 'Deletes the WAF exclusion filter; cannot be '
                                                                    'undone.',
 'datadog_v2_delete_application_security_waf_policy_8edbc3': 'Deletes the WAF Policy; cannot be undone.',
 'datadog_v2_delete_aws_scan_options_020f01': 'Deletes the AWS scan options; cannot be undone.',
 'datadog_v2_delete_azure_scan_options_5682b1': 'Deletes the Azure scan options; cannot be undone.',
 'datadog_v2_delete_csmthreats_agent_policy_830f11': 'Deletes the Workload Protection policy; cannot be undone.',
 'datadog_v2_delete_csmthreats_agent_rule_b24a04': 'Deletes the Workload Protection agent rule; cannot be undone.',
 'datadog_v2_delete_custom_framework_2eec5b': 'Deletes the custom framework; cannot be undone.',
 'datadog_v2_delete_gcp_scan_options_31b7da': 'Deletes the GCP scan options; cannot be undone.',
 'datadog_v2_delete_scanning_group_d1a2eb': 'Deletes a scanning group and its rules; cannot be undone.',
 'datadog_v2_delete_scanning_rule_f232f1': 'Deletes a scanning rule; cannot be undone.',
 'datadog_v2_delete_security_filter_645647': 'Deletes the security filter; cannot be undone.',
 'datadog_v2_delete_security_monitoring_critical_asset_40eecb': 'Deletes the critical asset; cannot be undone.',
 'datadog_v2_delete_security_monitoring_rule_478191': 'Deletes a detection rule and its version history; cannot be '
                                                      'undone.',
 'datadog_v2_delete_security_monitoring_suppression_4a462e': 'Deletes the suppression rule; cannot be undone.',
 'datadog_v2_delete_signal_notification_rule_e62955': 'Deletes the signal-based notification rule; cannot be undone.',
 'datadog_v2_delete_sync_config_58d6b7': 'Deletes the Storage Management configuration; cannot be undone.',
 'datadog_v2_delete_vulnerability_notification_rule_cffa5f': 'Deletes the vulnerability-based notification rule; '
                                                             'cannot be undone.',
 'datadog_v2_detach_case_43dbc7': 'Removes findings from their case; the findings and the case remain, attach them '
                                  'again to undo.',
 'datadog_v2_edit_security_monitoring_signal_6a0728': 'Changes the triage state or assignee of one signal; set the old '
                                                      'values again to undo.',
 'datadog_v2_edit_security_monitoring_signal_assignee_4d3a35': 'Changes the assignee of one signal; set the old '
                                                               'assignee again to undo.',
 'datadog_v2_edit_security_monitoring_signal_incidents_58cb65': 'Changes the incidents linked to one signal; set the '
                                                                'old list again to undo.',
 'datadog_v2_edit_security_monitoring_signal_state_6ab155': 'Changes the triage state of one signal; set the old state '
                                                            'again to undo.',
 'datadog_v2_mute_security_findings_7ffbb0': 'Mutes or unmutes findings, which changes alerting and reports; send the '
                                             'opposite request to undo.',
 'datadog_v2_patch_signal_notification_rule_77d74f': 'Changes the signal-based notification rule; the previous values '
                                                     'are not kept, set them back to undo.',
 'datadog_v2_patch_vulnerability_notification_rule_3c56d4': 'Changes the vulnerability-based notification rule; the '
                                                            'previous values are not kept, set them back to undo.',
 'datadog_v2_record_security_monitoring_rule_hygiene_actio_bac08a': 'Records a MUTED or ACK hygiene action on one '
                                                                    'rule, changing its health status; record a new '
                                                                    'action to override.',
 'datadog_v2_reorder_scanning_groups_50a118': 'Changes the order of sensitive data scanning groups, which changes '
                                              'which rules win; send the old order to undo.',
 'datadog_v2_restore_security_monitoring_rule_21bf9c': 'Replaces the rule with a historical version and creates a new '
                                                       'version; restore the previous version to undo.',
 'datadog_v2_send_security_monitoring_notification_preview_b8048e': "Sends a real test notification to the rule's "
                                                                    'targets; nothing is stored and the message cannot '
                                                                    'be recalled.',
 'datadog_v2_update_application_security_waf_custom_rule_7a0e4c': 'Replaces the WAF Custom Rule with the request '
                                                                  'content; the previous values are not kept (cannot '
                                                                  'be undone).',
 'datadog_v2_update_application_security_waf_exclusion_fil_585e61': 'Replaces the WAF exclusion filter with the '
                                                                    'request content; the previous values are not kept '
                                                                    '(cannot be undone).',
 'datadog_v2_update_application_security_waf_policy_ee6fbb': 'Replaces the WAF Policy with the request content; the '
                                                             'previous values are not kept (cannot be undone).',
 'datadog_v2_update_aws_scan_options_f92a9c': 'Changes the AWS scan options; the previous values are not kept, set '
                                              'them back to undo.',
 'datadog_v2_update_azure_scan_options_70e196': 'Changes the Azure scan options; the previous values are not kept, set '
                                                'them back to undo.',
 'datadog_v2_update_csmthreats_agent_policy_fa959c': 'Changes the Workload Protection policy; the previous values are '
                                                     'not kept, set them back to undo.',
 'datadog_v2_update_csmthreats_agent_rule_3d305e': 'Changes the Workload Protection agent rule; the previous values '
                                                   'are not kept, set them back to undo.',
 'datadog_v2_update_custom_framework_3fc2da': 'Replaces the whole custom framework version; the previous content is '
                                              'not kept (cannot be undone).',
 'datadog_v2_update_findings_assignee_d710c8': 'Sets or clears the assignee of up to 100 findings; set the old '
                                               'assignee again to undo.',
 'datadog_v2_update_findings_severity_0a1ae0': 'Sets or clears the manual severity override of up to 100 findings; the '
                                               'previous override is not kept.',
 'datadog_v2_update_gcp_scan_options_d4a34b': 'Changes the GCP scan options; the previous values are not kept, set '
                                              'them back to undo.',
 'datadog_v2_update_resource_evaluation_filters_996450': 'Replaces the whole set of resource evaluation filters; the '
                                                         'previous filters are not kept (cannot be undone, re-send the '
                                                         'old filters to restore).',
 'datadog_v2_update_scanning_group_047af0': 'Changes the Scanning Group; the previous values are not kept, set them '
                                            'back to undo.',
 'datadog_v2_update_scanning_rule_43cf99': 'Changes the Scanning Rule; the previous values are not kept, set them back '
                                           'to undo.',
 'datadog_v2_update_security_filter_8e9e38': 'Changes the security filter; the previous values are not kept, set them '
                                             'back to undo.',
 'datadog_v2_update_security_monitoring_critical_asset_d3fdd4': 'Changes the critical asset; the previous values are '
                                                                'not kept, set them back to undo.',
 'datadog_v2_update_security_monitoring_rule_4e2a98': 'Overwrites the detection rule and creates a new version; an '
                                                      'earlier version can be restored with the restore tool.',
 'datadog_v2_update_security_monitoring_suppression_61bf1c': 'Changes the suppression rule; the previous values are '
                                                             'not kept, set them back to undo.',
 'datadog_v2_upsert_sync_config_ff1666': 'Creates or replaces the Storage Management configuration of one bucket or '
                                         'container; the previous settings are not kept (cannot be undone).'}
