# Ollama-to-Hermes Host Relay Design

## Status

**Historical candidate; relay not selected.** Host inspection found no separate Docker-only Mac interface. An approved read-only Docker Desktop inspection reported the old Hermes network as an internal bridge on `172.18.0.0/16` with gateway `172.18.0.1`. A later one-shot host-network check succeeded, so the repository Compose example now uses that route; the relay remains unimplemented.

The host API check returned Ollama `0.40.25` from `127.0.0.1:11434`. Hermes resolved `host.docker.internal` after the Compose `host-gateway` mapping, but its TCP connection to port 11434 was refused. Ollama's documented default is to bind to loopback; `OLLAMA_HOST` changes its listener address. [Ollama FAQ](https://github.com/ollama/ollama/blob/main/docs/faq.mdx)

## Goal and boundary

Keep Ollama native and loopback-bound on macOS, while permitting only the Hermes container to call the local OpenAI-compatible inference routes. Keep Compose `internal: true`, publish no ports, mount no sockets or host folders beyond the two approved runtime directories, and avoid administrator privileges.

Docker Desktop routes container traffic through its own backend and virtualized Linux environment. Its special host name maps to a host-reachable address; it does not make an Ollama listener bound only to `127.0.0.1` accept connections at that address. [Docker Desktop networking](https://docs.docker.com/desktop/features/networking/), [Docker host-gateway mapping](https://docs.docker.com/compose/how-tos/networking/)

## Preferred candidate: temporary host-side HTTP relay

```text
Hermes container
  internal Compose network
  host.docker.internal:11435
          │ one local inference connection; no published container port
          ▼
macOS relay process
  bind: one verified Docker Desktop host-only interface address, port 11435
  upstream: fixed 127.0.0.1:11434
          ▼
native Ollama (unchanged)
```

The relay could be a small Python-standard-library process launched manually from this repository only while Hermes is in use. It would not install software, run as a service, or start at login. Hermes could point at the relay's `host.docker.internal:11435/v1` endpoint after an approved config update. This option is not currently safe to deploy because no Docker-only host bind address has been established. Binding to loopback would not solve the observed reachability problem; binding to the active LAN interface would broaden access.

The relay must be an HTTP-aware, fixed-destination forwarder rather than a general proxy. Its design requirements are:

- Bind to a single verified Docker Desktop host-only address, never `0.0.0.0` or a Wi-Fi/Ethernet address.
- Forward only `GET /v1/models` and `POST /v1/chat/completions` to fixed upstream `127.0.0.1:11434`.
- Preserve streamed chat responses; reject other paths, methods, redirects, and arbitrary destinations.
- Apply a request-size limit, short idle timeout, and bounded connection count.
- Do not log request bodies, authorization headers, prompts, model responses, or personal data.
- Run as the normal user with a minimal environment; no Docker socket, credentials, or filesystem access is needed by the relay logic.
- Stop it when Hermes is stopped. Do not add launchd persistence or a background service.

The Compose network stays internal and no container ports are published. A random local bearer token could further restrict clients, but adding one creates a secret that must be stored in the ignored runtime config. It should be optional only if the host-only address and Docker access boundary are independently demonstrated.

## Go/no-go checks before any implementation

1. Establish, with explicit approval, a Docker-reachable macOS address that is not the active LAN interface and is actually bindable by an unprivileged host process. The existing Compose bridge gateway does not establish this.
2. Confirm that the address used by `host.docker.internal` is actually bindable on the Mac and is not a LAN interface. Docker Desktop networking details can vary by version and settings.
3. Determine what peer address the host relay would observe for a Hermes request. Do not assume a container subnet allowlist works; Docker Desktop funnels VM traffic through its backend process.
4. Confirm the host-only interface is not reachable from the home LAN or public interfaces. If this cannot be shown without a privileged firewall/system change, reject the relay design under the current security constraints.
5. Implement and test the relay with synthetic requests only. Verify allowlisted paths, denied arbitrary destinations, streaming, request limits, no request logging, clean shutdown, and that it listens only on the approved interface.
6. Obtain separate approval before starting the host listener or changing the Hermes runtime config. No relay should be started as part of these checks.

## Trade-offs and alternatives

| Option | Benefit | Risk or cost | Decision |
| --- | --- | --- | --- |
| Temporary relay bound to a verified Docker-only interface | Keeps Ollama loopback-bound; can allowlist only the required API routes; no new package needed if implemented with Python stdlib | Adds a host process; Docker Desktop may not expose a stable bindable host-only address; requires careful interface and reachability validation | Preferred candidate, conditional on all go/no-go checks |
| Set `OLLAMA_HOST` to a verified Docker-only host address | Fewer components and less proxy code | Changes Ollama host configuration and requires service restart; interface stability and host exposure must be proved first | Not selected without explicit approval |
| Set `OLLAMA_HOST=0.0.0.0:11434` | Commonly makes a service reachable on host interfaces | Broad listener can expose unauthenticated Ollama to LAN or other reachable networks; no port-level access restriction is provided by `internal: true` alone | Reject under current policy |
| Docker host networking | Reaches host-local Ollama through localhost; the one-shot model-list test succeeded | Removes the internal bridge boundary and allows access to host-local TCP/UDP services; requires a Docker Desktop setting | Selected in repository example with the trade-off documented; private runtime config remains unchanged |
| Published port | Can alter reachability | Violates the no-published-ports requirement and can expose a service beyond the intended container | Reject |
| Host/container Unix-domain socket relay | Avoids a TCP listener on a host interface | Docker Desktop runs containers in a Linux VM; arbitrary host Unix-socket pass-through is not established for this setup and may fail under file sharing | Not selected without a separate compatibility proof |

`internal: true` prevents normal external routing; it is not a firewall that restricts access to one host port. A `host-gateway` mapping provides name/address resolution, not port-level authorization. If the Docker-only interface cannot be verified, the safe outcome is to leave Hermes disconnected from Ollama until an explicitly approved security boundary is available.

## Current decision

No safe relay address has been established, so the relay remains unimplemented. A separate one-shot test using Docker Desktop host networking successfully reached Ollama at `127.0.0.1:11434`; the repository Compose example now uses that mode. This is a different approach with broader host-local network access, documented in [hermes-local-agent.md](hermes-local-agent.md). Do not bind a relay to the active LAN interface or change Ollama to listen on a broader address.
