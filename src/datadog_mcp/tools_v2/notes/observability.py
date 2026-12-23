"""Review notes for this domain's v2 operations (see generated_ops/<domain>.py)."""
# Secret-looking keys that Synthetic test configs and results can carry (basic auth, signed requests, request headers).
MASKED = ("secure", "value")  # a record with secure=true keeps its value hidden
DROP_FIELDS: set[str] = {'access_key_id',
 'accesskey',
 'authorization',
 'client_secret',
 'clientsecret',
 'cookie',
 'password',
 'private_key',
 'privatekey',
 'proxy-authorization',
 'secretkey',
 'sessiontoken',
 'set-cookie'}
# Signed URLs that grant access to uploaded test files.
SECRET_TOOLS: set[str] = {'datadog_v2_get_test_file_multipart_presigned_urls_e22cc7', 'datadog_v2_get_test_file_download_url_3c11fe'}
EFFECTS: dict[str, str] = {'datadog_v2_abort_test_file_multipart_upload_cf6e80': 'Aborts an in-progress multipart upload of a test file; the uploaded parts are '
                                                       'discarded and the upload must be restarted.',
 'datadog_v2_add_read_role_to_archive_630280': 'Grants a role read access to the archive contents; it can be revoked again with the revoke '
                                               'tool.',
 'datadog_v2_add_role_to_restriction_query': 'Attaches a role to the restriction query and grants it the logs_read_data permission if '
                                             'missing; it can be detached again, but the permission grant is not reverted.',
 'datadog_v2_add_test_to_synthetics_downtime_28c482': 'Adds the test to the downtime so it is paused while the downtime is active; it can '
                                                      'be removed again with the remove tool.',
 'datadog_v2_cancel_downtime_1b77ce': 'Cancels the downtime so it is no longer active; this cannot be undone (it is kept about two days '
                                      'but cannot be reactivated).',
 'datadog_v2_complete_test_file_multipart_upload_400e8b': 'Completes a multipart upload and makes the file available to the Synthetic '
                                                          'test; it can be replaced by uploading again.',
 'datadog_v2_create_apm_retention_filter_554d26': 'Creates a new APM retention filter; it can be removed again with the matching delete '
                                                  'tool. Changes which spans are indexed, which can change cost.',
 'datadog_v2_create_derived_metric_9d5024': 'Creates a new derived metric; it can be removed again with the matching delete tool. It is '
                                            'computed from the formula and queries given.',
 'datadog_v2_create_downtime_d10afc': 'Creates a new downtime; it can be removed again with the matching delete tool. Matching monitors '
                                      'stop notifying while it is active.',
 'datadog_v2_create_historical_metrics_configuration_0452c7': 'Enables ingestion of historical metric points for the metric, which can '
                                                              'change cost; it can be disabled again with the delete tool.',
 'datadog_v2_create_logs_archive_332541': 'Creates a new log archive that writes logs to an external storage bucket; it can be removed '
                                          'again with the matching delete tool. Affects where log data is copied.',
 'datadog_v2_create_logs_custom_destination_8c4a04': 'Creates a new custom destination that forwards logs to an external endpoint; it can '
                                                     'be removed again with the matching delete tool. Log data leaves Datadog once it is '
                                                     'active.',
 'datadog_v2_create_logs_metric_89eedf': 'Creates a new log-based metric; it can be removed again with the matching delete tool. Starts '
                                         'generating the metric from newly ingested logs (no backfill).',
 'datadog_v2_create_maintenance_window_967e94': 'Creates a new maintenance window; it can be removed again with the matching delete tool. '
                                                'Event management stops creating alerts for matching events while it is active.',
 'datadog_v2_create_monitor_config_policy_de0421': 'Creates a new monitor configuration policy; it can be removed again with the matching '
                                                   'delete tool. It applies to monitors created afterwards.',
 'datadog_v2_create_monitor_notification_rule_e1bf14': 'Creates a new monitor notification rule; it can be removed again with the matching '
                                                       'delete tool. It adds recipients to matching monitors.',
 'datadog_v2_create_pipeline_f56418': 'Creates a new Observability Pipelines pipeline; it can be removed again with the matching delete '
                                      'tool. Workers that fetch its configuration start applying it.',
 'datadog_v2_create_restriction_query': 'Creates a new logs restriction query; it can be removed again with the matching delete tool. It '
                                        'limits which logs the roles attached to it can read.',
 'datadog_v2_create_spans_metric_e29d71': 'Creates a new span-based metric; it can be removed again with the matching delete tool. Starts '
                                          'generating the metric from newly ingested spans (no backfill).',
 'datadog_v2_create_synthetics_downtime_936458': 'Creates a new Synthetics downtime; it can be removed again with the matching delete '
                                                 'tool. Alerts and runs of the selected tests are paused while it is active.',
 'datadog_v2_create_synthetics_network_test_180a66': 'Creates a new Network Path Synthetic test; it can be removed again with the matching '
                                                     'delete tool. It starts running on its schedule, which can add cost.',
 'datadog_v2_create_synthetics_suite_c53ed4': 'Creates a new Synthetic test suite; it can be removed again with the matching delete tool.',
 'datadog_v2_create_tag_configuration_d4e20a': 'Creates a new metric tag configuration; it can be removed again with the matching delete '
                                               'tool. It limits which tags are queryable, which can change cost and break existing '
                                               'queries.',
 'datadog_v2_create_tag_indexing_rule_d995bd': 'Creates a new tag indexing rule; it can be removed again with the matching delete tool. It '
                                               'changes which tags are indexed for matching metrics, which can change cost.',
 'datadog_v2_create_tag_pipelines_ruleset_223db8': 'Creates a new tag pipeline ruleset; it can be removed again with the matching delete '
                                                   'tool. It starts enriching tags on incoming data.',
 'datadog_v2_delete_apm_retention_filter_9e554c': 'Deletes the APM retention filter (spans matching it stop being indexed by it). Cannot '
                                                  'be undone; it can only be recreated by hand.',
 'datadog_v2_delete_derived_metric_ad54ee': 'Deletes the derived metric (the call succeeds even if it did not exist). Cannot be undone; it '
                                            'can only be recreated by hand.',
 'datadog_v2_delete_historical_metrics_configuration_ef7a3b': 'Disables historical metrics ingestion for the metric; it can be enabled '
                                                              'again, but points sent in the meantime are rejected.',
 'datadog_v2_delete_logs_archive_dac3bc': 'Deletes the log archive configuration (logs already written to the bucket are not removed; logs '
                                          'are no longer archived). Cannot be undone; it can only be recreated by hand.',
 'datadog_v2_delete_logs_custom_destination_e857af': 'Deletes the custom destination (forwarding to it stops). Cannot be undone; it can '
                                                     'only be recreated by hand.',
 'datadog_v2_delete_logs_metric_83d925': 'Deletes the log-based metric and stops generating its data points. Cannot be undone; it can only '
                                         'be recreated by hand.',
 'datadog_v2_delete_maintenance_window_0f34f1': 'Deletes the maintenance window. Cannot be undone; it can only be recreated by hand.',
 'datadog_v2_delete_monitor_config_policy_c1dcce': 'Deletes the monitor configuration policy. Cannot be undone; it can only be recreated '
                                                   'by hand.',
 'datadog_v2_delete_monitor_notification_rule_f48008': 'Deletes the monitor notification rule (monitors stop using it). Cannot be undone; '
                                                       'it can only be recreated by hand.',
 'datadog_v2_delete_pipeline_187c0a': 'Deletes the pipeline (Workers stop receiving it). Cannot be undone; it can only be recreated by '
                                      'hand.',
 'datadog_v2_delete_restriction_query': 'Deletes the restriction query (roles attached to it lose that log restriction). Cannot be undone; '
                                        'it can only be recreated by hand.',
 'datadog_v2_delete_spans_metric_941b91': 'Deletes the span-based metric and stops generating its data points. Cannot be undone; it can '
                                          'only be recreated by hand.',
 'datadog_v2_delete_synthetics_downtime_57ea69': 'Deletes the Synthetics downtime. Cannot be undone; it can only be recreated by hand.',
 'datadog_v2_delete_synthetics_suites_b3fd3d': 'Deletes the listed Synthetic test suites. Cannot be undone.',
 'datadog_v2_delete_synthetics_tests_bced43': 'Deletes the listed Synthetic tests and their results. Cannot be undone.',
 'datadog_v2_delete_tag_configuration_65fdfb': 'Deletes the metric tag configuration (tags go back to the default, the metric queryability '
                                               'changes). Cannot be undone; it can only be recreated by hand.',
 'datadog_v2_delete_tag_indexing_rule_5c26b2': 'Soft-deletes the tag indexing rule and re-sequences the remaining rules. Cannot be undone; '
                                               'it can only be recreated by hand.',
 'datadog_v2_delete_tag_pipelines_ruleset_a9e8d5': 'Deletes the tag pipeline ruleset (its enrichment rules stop applying). Cannot be '
                                                   'undone; it can only be recreated by hand.',
 'datadog_v2_edit_synthetics_suite_dc0b91': 'Changes the Synthetic test suite (full replace); the previous settings are not kept and '
                                            'cannot be restored automatically.',
 'datadog_v2_get_test_file_multipart_presigned_urls_e22cc7': 'Starts a multipart upload for a Synthetic test file and returns signed '
                                                             'upload URLs; unused uploads can be aborted with the abort tool.',
 'datadog_v2_patch_global_variable_2db91f': 'Applies the JSON Patch operations to the Synthetic global variable, which changes every test '
                                            'using it; previous values are not kept and cannot be restored automatically.',
 'datadog_v2_patch_test_suite_0d72b6': 'Applies the JSON Patch operations to the Synthetic test suite; the previous values are not kept '
                                       'and cannot be restored automatically.',
 'datadog_v2_remove_role_from_archive_ac7152': 'Removes read access to the archive from a role; it can be granted again with the grant '
                                               'tool.',
 'datadog_v2_remove_role_from_restriction_query': 'Detaches a role from the restriction query, so the role is no longer restricted by it; '
                                                  'it can be attached again with the grant tool.',
 'datadog_v2_remove_test_from_synthetics_downtime_952fa0': 'Removes the test from the downtime so it is no longer paused by it; it can be '
                                                           'added again with the add tool.',
 'datadog_v2_reorder_apm_retention_filters_f2e095': 'Replaces the execution order of APM retention filters, which changes which spans are '
                                                    'indexed; the old order is not kept.',
 'datadog_v2_reorder_tag_indexing_rules_d3fe3c': 'Replaces the evaluation order of all tag indexing rules; the old order is not kept.',
 'datadog_v2_reorder_tag_pipelines_rulesets_ac6b85': 'Replaces the processing order of tag pipeline rulesets; the old order is not kept.',
 'datadog_v2_replace_restriction_query': 'Replaces the restriction query text, which changes which logs its roles can read; the old query '
                                         'is not kept.',
 'datadog_v2_set_on_demand_concurrency_cap_9515f8': 'Replaces the on-demand Synthetic test concurrency cap; the previous value is not kept '
                                                    '(note it first), and it affects cost.',
 'datadog_v2_submit_metrics_6f4c04': 'Sends metric data points into the organization. Submitted points cannot be removed afterwards, and '
                                     'they can add to custom metric cost.',
 'datadog_v2_update_apm_retention_filter_bf7bd0': 'Changes the APM retention filter; the previous settings are not kept and cannot be '
                                                  'restored automatically.',
 'datadog_v2_update_derived_metric_621510': 'Changes the derived metric formula and queries; the previous settings are not kept and cannot '
                                            'be restored automatically.',
 'datadog_v2_update_device_user_tags_9e27bb': 'Replaces the user tags of the device with the list sent; tags not in the list are removed '
                                              'and cannot be restored automatically.',
 'datadog_v2_update_downtime_06b68a': 'Changes the downtime (scope, schedule or message); the previous settings are not kept and cannot be '
                                      'restored automatically.',
 'datadog_v2_update_interface_user_tags_595f57': 'Replaces the user tags of the interface with the list sent; tags not in the list are '
                                                 'removed and cannot be restored automatically.',
 'datadog_v2_update_logs_archive_db44b3': 'Replaces the whole archive configuration (destination, query, tags) with the one sent; the '
                                          'previous configuration cannot be restored automatically.',
 'datadog_v2_update_logs_archive_order_749f62': 'Replaces the order in which log archives process logs; the old order is not kept and the '
                                                'change can alter what other archives receive.',
 'datadog_v2_update_logs_custom_destination_c654db': 'Changes the custom destination (endpoint, auth or query); logs may be forwarded to a '
                                                     'different endpoint; the previous settings are not kept and cannot be restored '
                                                     'automatically.',
 'datadog_v2_update_logs_metric_a60600': 'Changes the log-based metric (filter or group-by fields); the previous settings are not kept and '
                                         'cannot be restored automatically.',
 'datadog_v2_update_maintenance_window_08013b': 'Changes the maintenance window (name, query or schedule); the previous settings are not '
                                                'kept and cannot be restored automatically.',
 'datadog_v2_update_monitor_config_policy_b0b8bf': 'Changes the monitor configuration policy; the previous settings are not kept and '
                                                   'cannot be restored automatically.',
 'datadog_v2_update_monitor_notification_rule_513745': 'Changes the monitor notification rule (recipients or filter); the previous '
                                                       'settings are not kept and cannot be restored automatically.',
 'datadog_v2_update_pipeline_d8702f': 'Replaces the pipeline configuration; the previous configuration cannot be restored automatically '
                                      'and Workers apply the new one.',
 'datadog_v2_update_restriction_query': 'Changes the restriction query text, which changes which logs its roles can read; the old query is '
                                        'not kept.',
 'datadog_v2_update_spans_metric_d889bd': 'Changes the span-based metric (filter and group-by fields); the previous settings are not kept '
                                          'and cannot be restored automatically.',
 'datadog_v2_update_synthetics_downtime_b9add5': 'Changes the Synthetics downtime; the previous settings are not kept and cannot be '
                                                 'restored automatically.',
 'datadog_v2_update_synthetics_network_test_609722': 'Changes the Network Path Synthetic test (full replace); the previous settings are '
                                                     'not kept and cannot be restored automatically.',
 'datadog_v2_update_tag_configuration_5326b3': 'Changes the metric tag configuration (queryable tags and aggregations); previously '
                                               'queryable tags may stop being queryable; the previous settings are not kept and cannot be '
                                               'restored automatically.',
 'datadog_v2_update_tag_indexing_rule_b3a935': 'Changes the given fields of the tag indexing rule; previous values are not kept and cannot '
                                               'be restored automatically.',
 'datadog_v2_update_tag_pipelines_ruleset_0f9e6a': 'Changes the tag pipeline ruleset; the previous settings are not kept and cannot be '
                                                   'restored automatically.'}
