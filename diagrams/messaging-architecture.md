# BiXssenger architecture

Public-safe conceptual view; no live addresses or private configuration.

```mermaid
flowchart TD
  A[Android and Web clients] --> B[Caddy and Matrix discovery]
  B --> C[Matrix Synapse]
  C --> D[PostgreSQL]
  A --> E[MatrixRTC / LiveKit / TURN]
  C --> F[FluffyGate / FCM]
  G[Home monitoring and backup] --> H[WireGuard]
  H --> C
  G --> I[Prometheus / Grafana / Restic NAS]
```

[BiXssenger project](../projects/bixssenger.md)
