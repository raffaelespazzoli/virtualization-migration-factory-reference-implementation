# OpenShift Pipelines Operator

Installs **Red Hat OpenShift Pipelines** (Tekton) via ACM `OperatorPolicy`. Required prerequisite for Builds for Red Hat OpenShift / Shipwright — without it, `ShipwrightBuild` reconciliation fails with `tekton operator not installed` and the Shipwright API CRDs never appear.

## Upstream Project

- **Product:** Red Hat OpenShift Pipelines
- **Documentation:** https://docs.redhat.com/en/documentation/red_hat_openshift_pipelines/
- **Operator:** `openshift-pipelines-operator-rh`
- **Channel:** `latest` (currently CSV `openshift-pipelines-operator-rh.v1.24.4`)
- **Source:** `redhat-operators`

## Lifecycle Parts

| Part | Sync-Wave | Purpose |
|------|-----------|---------|
| `openshift-pipelines-operator` | 5 | OperatorPolicy only (reuses `openshift-operators`) |

The operator creates `TektonConfig` and deploys Pipelines components into `openshift-pipelines` automatically — no separate instance component in this fleet yet.

## Configuration

- Subscription namespace: `openshift-operators` (platform default for AllNamespaces operators)
- OperatorGroup: omitted — reuses the cluster-owned `global-operators` group (same pattern as `power-monitoring-operator` / `odf-multicluster-operator`)
- No namespace manifest — `openshift-operators` already exists
- Upgrade approval: Automatic

## Cluster Deployment

| Cluster | Source |
|---------|--------|
| prod-group clusters | `groups/prod/values.yaml` |

## Dependencies

- **Depends on:** Nothing
- **Depended on by:** `openshift-builds-operator` (Shipwright controllers / `builds.shipwright.io` CRDs). Pipelines is wave 5; Builds is wave 6 so Tekton is present first.

## Customization Points

- Pin `pipelines-1.24` (or another version channel) instead of `latest` in `operator-policy.yaml` for tighter upgrades.
- Day-2 `TektonConfig` tuning can become an `openshift-pipelines-configuration` component later if needed.
