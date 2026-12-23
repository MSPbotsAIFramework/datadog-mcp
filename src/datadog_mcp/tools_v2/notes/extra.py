"""Review notes for the extra v2 operations (see generated_ops/extra.py)."""
# Keys and tokens: only the tools in SECRET_TOOLS return them (create / full get / update of keys and tokens); all others drop them.
DROP_FIELDS: set[str] = {'client_secret', 'token', 'password', 'api_key', 'app_key', 'private_key', 'application_key', 'access_token', 'key', 'secret'}
# Create / full get / update of API keys, application keys and tokens return the key value in plain text.
SECRET_TOOLS: set[str] = {'datadog_v2_create_apikey_6e4689',
 'datadog_v2_create_current_user_application_key_b55959',
 'datadog_v2_create_personal_access_token_ea308a',
 'datadog_v2_create_service_account_access_token_7af1a5',
 'datadog_v2_create_service_account_application_key_0d5baa',
 'datadog_v2_get_apikey_92e630',
 'datadog_v2_get_application_key_ef9fcd',
 'datadog_v2_get_current_user_application_key_fbde53',
 'datadog_v2_update_apikey_dba7f4',
 'datadog_v2_update_application_key_7166c4',
 'datadog_v2_update_current_user_application_key_e530e2'}
EFFECTS: dict[str, str] = {'datadog_v2_acknowledge_on_call_page_d53c43': 'Acknowledges the page and stops its escalation; the acknowledgement cannot be undone.',
 'datadog_v2_create_apikey_6e4689': 'Creates a new API key and returns its value; anyone holding it can send data to the org. Delete the '
                                    'key to undo.',
 'datadog_v2_create_current_user_application_key_b55959': 'Creates a new application key for the current user and returns its value; '
                                                          'delete the key to undo.',
 'datadog_v2_create_event_66819e': 'Posts a new event to the event stream; it cannot be deleted through this API.',
 'datadog_v2_create_on_call_page_7738eb': 'Creates an On-Call page and notifies the target; notifications already sent cannot be recalled, '
                                          'but the page can be resolved.',
 'datadog_v2_create_personal_access_token_ea308a': 'Creates a new personal access token and returns its value once; revoke the token to '
                                                   'undo.',
 'datadog_v2_create_security_agent_situational_knowledge_355f48': 'Creates a new situational knowledge entry for the Security Agent; it '
                                                                  'can be deleted again.',
 'datadog_v2_create_security_agent_skill_b510e8': 'Creates a new skill for the Security Agent; it can be deleted again.',
 'datadog_v2_create_security_findings_automation_due_date__bda25f': 'Creates a new due date rule that is applied to security findings; it '
                                                                    'can be deleted again.',
 'datadog_v2_create_security_findings_automation_inbox_rul_d89bed': 'Creates a new inbox rule that is applied to security findings; it can '
                                                                    'be deleted again.',
 'datadog_v2_create_security_findings_automation_mute_rule_d83972': 'Creates a new mute rule that is applied to security findings; it can '
                                                                    'be deleted again.',
 'datadog_v2_create_security_findings_automation_severity__d22277': 'Creates a new severity modifier rule that is applied to security '
                                                                    'findings; it can be deleted again.',
 'datadog_v2_create_security_findings_automation_ticket_cr_ff07ee': 'Creates a new ticket creation rule that is applied to security '
                                                                    'findings; it can be deleted again.',
 'datadog_v2_create_service_account_access_token_7af1a5': 'Creates a new access token for the service account and returns its value once; '
                                                          'revoke the token to undo.',
 'datadog_v2_create_service_account_application_key_0d5baa': 'Creates a new application key for the service account and returns its value; '
                                                             'delete the key to undo.',
 'datadog_v2_delete_security_agent_situational_knowledge_399324': 'Deletes the situational knowledge entry; it cannot be restored.',
 'datadog_v2_delete_security_agent_skill_c6bee3': 'Deletes the skill; it cannot be restored.',
 'datadog_v2_delete_security_findings_automation_due_date__bd6519': 'Deletes the due date rule; it cannot be restored (create a new one), '
                                                                    'and findings already changed by it are not reverted.',
 'datadog_v2_delete_security_findings_automation_inbox_rul_a8a944': 'Deletes the inbox rule; it cannot be restored (create a new one), and '
                                                                    'findings already changed by it are not reverted.',
 'datadog_v2_delete_security_findings_automation_mute_rule_6bbfe2': 'Deletes the mute rule; it cannot be restored (create a new one), and '
                                                                    'findings already changed by it are not reverted.',
 'datadog_v2_delete_security_findings_automation_severity__e1d7b5': 'Deletes the severity modifier rule; it cannot be restored (create a '
                                                                    'new one), and findings already changed by it are not reverted.',
 'datadog_v2_delete_security_findings_automation_ticket_cr_1940eb': 'Deletes the ticket creation rule; it cannot be restored (create a new '
                                                                    'one), and findings already changed by it are not reverted.',
 'datadog_v2_disable_security_findings_automation_default__3a4e9a': 'Disables the default inbox rule for the org; findings are no longer '
                                                                    'routed by it. It can be enabled again.',
 'datadog_v2_enable_security_findings_automation_default_i_bc5686': 'Enables the default inbox rule for the org; matching findings are '
                                                                    'routed by it. It can be disabled again.',
 'datadog_v2_escalate_on_call_page_c7a9e8': 'Escalates the page to the next level of the escalation policy and notifies more people; this '
                                            'cannot be undone.',
 'datadog_v2_reorder_security_findings_automation_due_date_4dd93f': 'Changes the evaluation order of the due date rules; the previous '
                                                                    'order is not kept but can be set again.',
 'datadog_v2_reorder_security_findings_automation_inbox_ru_47779a': 'Changes the evaluation order of the inbox rules; the previous order '
                                                                    'is not kept but can be set again.',
 'datadog_v2_reorder_security_findings_automation_mute_rul_3e3984': 'Changes the evaluation order of the mute rules; the previous order is '
                                                                    'not kept but can be set again.',
 'datadog_v2_reorder_security_findings_automation_severity_256f21': 'Changes the evaluation order of the severity modifier rules; the '
                                                                    'previous order is not kept but can be set again.',
 'datadog_v2_reorder_security_findings_automation_ticket_c_b3eae5': 'Changes the evaluation order of the ticket creation rules; the '
                                                                    'previous order is not kept but can be set again.',
 'datadog_v2_reroute_on_call_page_fbbba0': 'Reroutes the page to another team or user; notifications already sent cannot be recalled.',
 'datadog_v2_resolve_on_call_page_d18596': 'Marks the page as resolved and stops its notifications; it cannot be reopened.',
 'datadog_v2_submit_cilog_29e503': 'Sends CI job logs to Datadog, where they are stored and billed as logs; sent logs cannot be deleted '
                                   'through this API.',
 'datadog_v2_submit_log_3797c5': 'Sends logs to Datadog, where they are stored and billed as logs; sent logs cannot be deleted through '
                                 'this API.',
 'datadog_v2_submit_product_analytics_event_6fca02': 'Sends server-side events to Product Analytics; sent events cannot be deleted through '
                                                     'this API.',
 'datadog_v2_update_apikey_dba7f4': 'Changes the name or settings of the API key; old values are overwritten and cannot be restored '
                                    'automatically.',
 'datadog_v2_update_application_key_7166c4': 'Changes the name or scopes of the application key; old values are overwritten and cannot be '
                                             'restored automatically.',
 'datadog_v2_update_current_user_application_key_e530e2': 'Changes the name or scopes of the current user application key; old values are '
                                                          'overwritten and cannot be restored automatically.',
 'datadog_v2_update_security_agent_global_knowledge_2506c3': 'Overwrites the global knowledge of the Security Agent; the previous content '
                                                             'cannot be restored automatically.',
 'datadog_v2_update_security_agent_situational_knowledge_18da9a': 'Overwrites the situational knowledge entry; the previous content cannot '
                                                                  'be restored automatically.',
 'datadog_v2_update_security_agent_skill_34e499': 'Overwrites the skill; the previous content cannot be restored automatically.',
 'datadog_v2_update_security_findings_automation_due_date__1ea231': 'Overwrites the due date rule; the previous definition cannot be '
                                                                    'restored automatically, and findings already changed by it are not '
                                                                    'reverted.',
 'datadog_v2_update_security_findings_automation_inbox_rul_42e232': 'Overwrites the inbox rule; the previous definition cannot be restored '
                                                                    'automatically, and findings already changed by it are not reverted.',
 'datadog_v2_update_security_findings_automation_mute_rule_7641b9': 'Overwrites the mute rule; the previous definition cannot be restored '
                                                                    'automatically, and findings already changed by it are not reverted.',
 'datadog_v2_update_security_findings_automation_severity__7184e0': 'Overwrites the severity modifier rule; the previous definition cannot '
                                                                    'be restored automatically, and findings already changed by it are not '
                                                                    'reverted.',
 'datadog_v2_update_security_findings_automation_ticket_cr_ecd59d': 'Overwrites the ticket creation rule; the previous definition cannot '
                                                                    'be restored automatically, and findings already changed by it are not '
                                                                    'reverted.',
 'datadog_v2_upload_id_pmetadata_930dae': 'Replaces the SAML identity provider metadata of the org; wrong metadata can lock users out of '
                                          'SAML login, and the previous metadata cannot be restored automatically.',
 'datadog_v2_upload_llmobs_dataset_records_file_0f86dd': 'Adds the records in the uploaded file to the dataset; with overwrite set, '
                                                         'existing records are replaced and cannot be restored.'}
