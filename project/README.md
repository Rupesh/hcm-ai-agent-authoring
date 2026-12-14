# Customer and use-case workspaces

Use `project/<customer-context>/<use-case>/` for each active authoring engagement. Prepare new document workspaces from [the starter](_template/README.md). Folder names are organizational labels, not credentials or customer data.

Active workspaces are ignored by Git and excluded from release. Only this guide and `_template/` belong in the distributable framework. Secure operational storage, retention, and access controls must still be configured for deployment; Git ignore is not access control.

Create each engagement from the generic starter and record its own requirements, specification, decisions, current confirmation and separate approvals. No active customer workspace or completed review/runtime result is supplied by this source distribution.

Keep generated Studio artifacts under the workspace's `studio/`. Keep credentials outside all project files, including ignored ones. Approved sensitive evidence belongs only in supported protected storage. Promote reviewed, sanitized examples deliberately into `examples/`.
