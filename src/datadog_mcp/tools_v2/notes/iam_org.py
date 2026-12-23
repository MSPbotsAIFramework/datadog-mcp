"""Review notes for this domain's v2 operations (see generated_ops/<domain>.py)."""
# No operation of this domain returns a key, token or password in plain text (keys and tokens come back as last4 / public_portion only);
# the names below are dropped as a precaution, e.g. if the vendor ever adds them to a list or get answer.
DROP_FIELDS: set[str] = {"key", "api_key", "app_key", "application_key", "client_secret", "secret", "password", "private_key", "token", "access_token"}
SECRET_TOOLS: set[str] = set()  # none: create-key operations (the only ones that return a key) are not in this table
# additive creates / grants: not overwrites
ADDITIVE: set[str] = {
    "datadog_v2_clone_role_d50c5c",
}
EFFECTS: dict[str, str] = {
    "datadog_v2_delete_apikey_aa7564":
        "Deletes the API key; clients using it stop working at once and the key cannot be restored (a new one must be created).",
    "datadog_v2_delete_application_key_db7586":
        "Deletes the application key; clients using it stop working at once and the key cannot be restored.",
    "datadog_v2_create_auth_nmapping_732696":
        "Creates a SAML AuthN mapping that assigns a role to users with a given SAML attribute; delete the mapping to undo.",
    "datadog_v2_delete_auth_nmapping_03aa1f":
        "Deletes the AuthN mapping; matching SAML users lose the mapped role at next login; it can be created again but is not restored.",
    "datadog_v2_update_auth_nmapping_bf9366":
        "Changes the role or SAML attribute of the AuthN mapping; the old values are overwritten and cannot be restored automatically.",
    "datadog_v2_update_current_user_58be24":
        "Changes the name, title, email or disabled flag of the authenticated user; old values are overwritten and cannot be restored automatically.",
    "datadog_v2_delete_current_user_application_key_2484cd":
        "Deletes an application key owned by the current user; clients using it stop working and the key cannot be restored.",
    "datadog_v2_create_data_deletion_request_d6b76e":
        "Starts deleting the data matching the query from the product; deleted data cannot be recovered once processed, so cancel quickly if wrong.",
    "datadog_v2_cancel_data_deletion_request_784e9e":
        "Cancels a pending data deletion request; data already deleted is not restored, and a cancelled request cannot be resumed.",
    "datadog_v2_patch_domain_allowlist_25bfe5":
        "Overwrites the email domain allowlist and its enabled state; the previous list cannot be restored automatically.",
    "datadog_v2_update_identity_provider_12139d":
        "Enables or disables an identity provider for the org, which can lock users out of login; it can be switched back.",
    "datadog_v2_update_ipallowlist_a71024":
        "Overwrites the IP allowlist entries and enabled state; wrong entries can lock users and API clients out; the previous list cannot be restored automatically.",
    "datadog_v2_update_login_org_configs_max_session_duration_8ef808":
        "Sets the maximum login session duration for the org; the previous value is overwritten and can be set again.",
    "datadog_v2_delete_org_authorized_client_ba2043":
        "Disables the OAuth2 client authorization for the org; users of that client lose access and it cannot be undone from here.",
    "datadog_v2_update_org_authorized_client_f9da03":
        "Enables or disables an OAuth2 client authorization for the org; the change can be reversed by setting it back.",
    "datadog_v2_delete_org_authorized_client_all_user_authori_9439d8":
        "Disables all authorizations of one user for the client; the user must authorize again and this cannot be undone.",
    "datadog_v2_delete_org_authorized_client_user_authorizati_e21995":
        "Disables one user authorization for the client; the user must authorize again and this cannot be undone.",
    "datadog_v2_update_org_config_ce447c":
        "Changes the value of an org setting; the old value is overwritten and can be restored only by setting it again.",
    "datadog_v2_create_org_connections_555725":
        "Creates a connection that shares data between this org and another org; delete the connection to undo.",
    "datadog_v2_delete_org_connections_2ad9e5":
        "Deletes the org connection, stopping data sharing; it cannot be undone and must be created again.",
    "datadog_v2_update_org_connections_7a807f":
        "Changes the connection types of an org connection; old values are overwritten and cannot be restored automatically.",
    "datadog_v2_revoke_personal_access_token_d093c9":
        "Revokes the personal access token; clients using it stop working and it cannot be restored.",
    "datadog_v2_update_personal_access_token_9e3247":
        "Changes the name or scopes of a personal access token; old values are overwritten and cannot be restored automatically.",
    "datadog_v2_delete_restriction_policy_f16dd7":
        "Deletes the restriction policy of the resource, so it falls back to default permissions; the old policy cannot be restored.",
    "datadog_v2_update_restriction_policy_5c6c8d":
        "Replaces the restriction policy of the resource (who may view or edit it); the old policy is overwritten and cannot be restored automatically.",
    "datadog_v2_create_role_7137cd":
        "Creates a new role with the given permissions; delete the role to undo.",
    "datadog_v2_delete_role_e8bfbe":
        "Deletes the role; users lose its permissions and the role cannot be restored.",
    "datadog_v2_update_role_e9b4cc":
        "Changes the name or permissions of a role, which affects all its users; old values cannot be restored automatically.",
    "datadog_v2_clone_role_d50c5c":
        "Creates a new role copying the permissions of an existing role; delete the new role to undo.",
    "datadog_v2_remove_permission_from_role_e88c95":
        "Removes a permission from the role, so its users lose it; it can be granted again.",
    "datadog_v2_add_permission_to_role_b918d7":
        "Grants a permission to the role, so all its users gain it; it can be removed again.",
    "datadog_v2_remove_user_from_role_21cdb2":
        "Removes a user from the role, so the user loses its permissions; the user can be added again.",
    "datadog_v2_add_user_to_role_bf6bee":
        "Adds a user to the role, so the user gains its permissions; the user can be removed again.",
    "datadog_v2_update_samlconfiguration_7e8dc8":
        "Changes SAML login settings (IdP-initiated login, JIT domains, default role); old values are overwritten and cannot be restored automatically.",
    "datadog_v2_create_service_account_64685c":
        "Creates a service account user in the org; disable the account to undo.",
    "datadog_v2_revoke_service_account_access_token_e4d4ae":
        "Revokes a service account access token; clients using it stop working and it cannot be restored.",
    "datadog_v2_update_service_account_access_token_2d1b99":
        "Changes the name or scopes of a service account access token; old values are overwritten and cannot be restored automatically.",
    "datadog_v2_delete_service_account_application_key_a994cb":
        "Deletes an application key of the service account; clients using it stop working and it cannot be restored.",
    "datadog_v2_update_service_account_application_key_19284c":
        "Changes the name or scopes of a service account application key; old values are overwritten and cannot be restored automatically.",
    "datadog_v2_delete_user_authorized_clients_by_client_52da71":
        "Disables all of the current user's authorizations for the client; the user must authorize again and this cannot be undone.",
    "datadog_v2_delete_user_authorized_client_ace105":
        "Disables the current user's authorization for the client; the user must authorize again and this cannot be undone.",
    "datadog_v2_send_invitations_c8c186":
        "Sends invitation emails to the listed users; the emails cannot be recalled, pending invitations can be cancelled.",
    "datadog_v2_create_user_55254f":
        "Creates a user in the org; it cannot be deleted, only disabled to undo.",
    "datadog_v2_disable_user_32cd4e":
        "Disables the user, who can no longer log in; the user can be re-enabled by an update (undo).",
    "datadog_v2_update_user_b38b46":
        "Changes the user's name, email, disabled flag or similar fields; old values are overwritten and cannot be restored automatically.",
    "datadog_v2_delete_user_invitations_2e05aa":
        "Cancels all pending invitations of the user; they cannot be restored, send new invitations instead.",
    "datadog_v2_update_user_identity_providers_efcd01":
        "Overwrites the identity provider overrides of the user, changing how the user may log in; the old set cannot be restored automatically.",
}
