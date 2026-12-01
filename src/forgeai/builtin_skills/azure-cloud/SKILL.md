---
name: azure-cloud
description: Azure - subscriptions, AKS, App Service, Key Vault, Entra ID, Monitor, and Azure security best practices.
keywords: [azure, aks, keyvault, entra, bicep, arm, appservice, azd, blob, monitor]
allowed_tools: []
---

# Azure

- Confirm subscription and resource group (`az account show`) before acting; start with read-only `list`/`show` commands.
- Identity: managed identities over secrets, RBAC least privilege, Conditional Access/MFA; keep secrets in Key Vault.
- Security: private endpoints, NSGs, Defender for Cloud recommendations, storage public access disabled.
- IaC with Bicep/Terraform; use `what-if`/`plan` before deploy; never delete resources without explicit approval.
- Enable the `azure` MCP server (`/mcp add azure`) after `az login`.
