# ZTWIM Instance

Deploys the **Zero Trust Workload Identity Manager (ZTWIM)** operand CRs that create the SPIFFE/SPIRE infrastructure on the cluster.

## What It Does

This component creates five cluster-scoped singleton operand CRs (all named `cluster`). The operator's managed workloads (Deployments, StatefulSets, Routes) run in the `zero-trust-workload-identity-manager` namespace:

| CR | Purpose |
|---|---|
| `ZeroTrustWorkloadIdentityManager` | Primary manager — sets trust domain and cluster name |
| `SpireServer` | Central identity authority — issues SVIDs, manages CA, exposes OIDC |
| `SpireAgent` | Node-level DaemonSet — attests workloads via k8sPSAT |
| `SpiffeCSIDriver` | CSI driver — mounts SPIFFE credentials into pods |
| `SpireOIDCDiscoveryProvider` | OIDC endpoint — enables external JWT-SVID validation (e.g. Vault) |
| `ClusterIssuer` (× 2) + `Certificate` | cert-manager self-signed bootstrap + root CA cert + CA ClusterIssuer for SPIRE UpstreamAuthority |

## Deployment Order

The ZTWIM operator controller handles internal ordering, but resources are listed in the recommended sequence:

1. `ZeroTrustWorkloadIdentityManager` (creates controller infrastructure)
2. `SpireServer` (central identity authority)
3. `SpireAgent` (node-level agent DaemonSet)
4. `SpiffeCSIDriver` (CSI driver for workload socket mounting)
5. `SpireOIDCDiscoveryProvider` (OIDC endpoint for external JWT validation)
6. cert-manager `ClusterIssuer` + `Certificate` resources for UpstreamAuthority (self-signed bootstrap, root CA cert, CA ClusterIssuer)

## Customization

The base component uses `PLACEHOLDER` values that **must** be patched via a cluster overlay:

| Field | CR | Example Value |
|---|---|---|
| `trustDomain` | ZeroTrustWorkloadIdentityManager | `etl7.ocp.rht-labs.com` |
| `clusterName` | ZeroTrustWorkloadIdentityManager | `etl7` |
| `jwtIssuer` | SpireServer, SpireOIDCDiscoveryProvider | `https://oidc-discovery.apps.<cluster-domain>` |
| `storageClass` | SpireServer | `ontap-nas` |
| `upstreamAuthority.certManager` | SpireServer | issuer name, kind, namespace |

> **⚠️ cert-manager resources:** The root CA Certificate is created in `zero-trust-workload-identity-manager` (via the component's namespace transformer). The resulting Secret (`spire-root-ca-secret`) is directly mountable by the SPIRE Server StatefulSet for x509pop. Reflector auto-mirrors it to `cert-manager` for the ClusterIssuers, and the `edge-manager` namespace is allowed to pull a copy (`flightctl-ca`) for Red Hat Edge Manager. **Requires `reflector-operator` to be deployed** (sync-wave 5).

> **⚠️ CREATE_ONLY_MODE:** The etl7 `ztwim-operator` overlay sets `CREATE_ONLY_MODE=true` on the operator Subscription (via `OperatorPolicy.spec.subscription.config.env`). This prevents the operator from reconciling (overwriting) the x509pop patches applied by the `x509pop-setup` Job. See OCP 4.22 ZTWIM docs §12.12.

> **⚠️ Immutable fields:** `trustDomain`, `clusterName`, and `bundleConfigMap` on ZeroTrustWorkloadIdentityManager, and all `persistence` fields on SpireServer, are immutable after creation (CEL-enforced). If set incorrectly, the CRs must be deleted and recreated.

> **⚠️ Storage class selection:** The SpireServer PVC must use a storage class that correctly applies `fsGroup` permissions. iSCSI-backed storage classes (e.g. `ontap-san`) may fail to apply fsGroup, causing the sqlite3 datastore to be unwritable by the non-root SPIRE process. Prefer NFS-backed (`ontap-nas`) or Ceph RBD (`ocs-storagecluster-ceph-rbd`, `fsGroupPolicy: File`) storage classes.

> **⚠️ jwtIssuer consistency:** The `jwtIssuer` value MUST be identical on both `SpireServer` and `SpireOIDCDiscoveryProvider`. A mismatch causes JWT validation failures.

## Sync Wave

This component runs at sync-wave **15** (instance tier), after the `ztwim-operator` at wave 5.

## Context

- **Epic:** Zero-Trust Secret Delivery to VM Workloads via SPIFFE/Vault on etl7
- **Depends on:** `ztwim-operator` (Story 1.1) — operator must be installed for CRDs to exist
- **Next in chain:** Story 1.5 (SPIRE↔Vault Trust) uses the OIDC discovery Route URL
- **Create-only mode:** The `ztwim-operator` overlay sets `CREATE_ONLY_MODE=true` on the Subscription to prevent the operator from overwriting x509pop patches. Without create-only mode, the operator reverts those mutations.
- **SpireAgent and SpiffeCSIDriver** are deployed with defaults as part of the standard operand set. They are not used by the VM in this experiment (the VM uses x509pop attestation separately), but the OIDC Discovery Provider depends on the CSI driver and SpireAgent for its own ClusterSPIFFEID identity.
