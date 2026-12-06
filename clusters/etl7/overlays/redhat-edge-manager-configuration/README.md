# Flight Control bootstrap

Applies non-CRD Flight Control objects (`Repository`, `ResourceSync`) via an Argo CD PostSync Job.

## OCI registry credentials

1. Create a dockerconfigjson Secret in `edge-manager` (not committed):

```bash
oc create secret docker-registry registry-credentials \
  -n edge-manager \
  --docker-server=quay.io \
  --docker-username='raffaelespazzoli' \
  --docker-password='YOUR_QUAY_TOKEN' \
  --docker-email='unused@example.com'
```

Or from an existing podman/docker login:

```bash
oc create secret generic registry-credentials \
  -n edge-manager \
  --type=kubernetes.io/dockerconfigjson \
  --from-file=.dockerconfigjson=$HOME/.docker/config.json
```

2. The Job mounts that Secret, downloads `flightctl` from the CLI artifacts Route (`curl -k` + tar), injects `ociAuth` via `inject-oci-auth.py`, logs in as `flightctl-admin`, then `flightctl apply`s the bootstrap objects.

`rbac.yaml` binds Group `cluster-admin` (raffa) and SA `flightctl-admin` to `view` + `flightctl-admin-edge-manager` in this namespace.

## Manual Job run (without Argo)

```bash
oc apply -k platform/flightctl-bootstrap/
oc -n edge-manager delete job flightctl-bootstrap --ignore-not-found
oc apply -k platform/flightctl-bootstrap/
oc -n edge-manager logs -f job/flightctl-bootstrap
```
