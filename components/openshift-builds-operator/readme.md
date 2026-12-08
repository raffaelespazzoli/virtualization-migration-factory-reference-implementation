# OpenShift Builds Operator (Shipwright)

Installs **Builds for Red Hat OpenShift**, the productized Shipwright build framework, via ACM `OperatorPolicy`. After install the operator creates the cluster-scoped `OpenShiftBuild` / `ShipwrightBuild` operands and runs the Shipwright controller, webhook, and Shared Resource CSI driver in `openshift-builds`.

## Upstream Project

- **Product:** Builds for Red Hat OpenShift
- **Documentation:** https://docs.redhat.com/en/documentation/builds_for_red_hat_openshift/
- **Operator:** `openshift-builds-operator`
- **Channel:** `latest` (currently CSV `openshift-builds-operator.v1.9.2`)
- **Source:** `redhat-operators`

## Lifecycle Parts

| Part | Sync-Wave | Purpose |
|------|-----------|---------|
| `openshift-builds-operator` | 5 | Namespace + OperatorPolicy (AllNamespaces) |

No separate instance component: the operator reconciles the default `OpenShiftBuild`/`ShipwrightBuild` cluster resources itself.

## Configuration

- Namespace: `openshift-builds`
- Install mode: All namespaces (OperatorGroup without `targetNamespaces`)
- Upgrade approval: Automatic

## Cluster Deployment

| Cluster | Source |
|---------|--------|
| prod-group clusters | `groups/prod/values.yaml` |

## Dependencies

- **Red Hat OpenShift Pipelines Operator** is a documented prerequisite. Controllers and Tekton-related pods are expected in `openshift-operators`. This fleet does not yet ship a Pipelines component — install Pipelines on the cluster before relying on Builds.
- Components that create `Build` / `BuildRun` CRs (for example edge image builds) should sync after wave 5.

## Customization Points

- Pin a version channel (e.g. `builds-1.9`) instead of `latest` in `operator-policy.yaml` if you need tighter upgrade control.
- Optional day-2 patches on `OpenShiftBuild/cluster` (for example disabling Shipwright components) belong in a future `openshift-builds-configuration` component or cluster overlay.
