# BiXssenger: a private messaging service

I wanted a messenger for a small circle of trusted people, with control over the server and a client that is easy to set up. What began as a Matrix deployment grew into an Android development and operations project.

## From the server to the phone

The service runs on a separate Debian VPS with Docker. Caddy handles HTTPS and Matrix discovery, Synapse uses PostgreSQL, and a web client complements the Android app. Both IPv4 and IPv6 access were checked. Public registration and federation remain closed; the service is not intended for general sign-up.

MatrixRTC, LiveKit, TURN and the token service provide the calling infrastructure. A separate WireGuard connection brings monitoring and encrypted backup traffic into my home infrastructure. Chat delivery does not require the home NAS or the tunnel to be online.

## Making the Android client easier to use

I adapted the open-source Flutter client FluffyChat rather than writing a new Matrix implementation. The stable BiXssenger Android release on 4 December 2026 is 0.2.51. I keep the matching source, license notices and signed APK together; the server and Android release versions are independent.

The app starts outgoing calls with the microphone on and the camera off. The user can choose video before calling or enable it later. I also improved incoming-call avatars, added a permission explanation for Android full-screen notifications and provided a manual update check in the app. Updates use the same signing identity and do not require uninstalling the previous app.

With the preceding pilot build I tested full-screen calls on Android 14, 16 and 17, including the permission prompt on the latter device. The stable release was built and its signatures and download integrity were checked. I then successfully updated a handset. A complete post-release test on every phone remains open.

## A simpler way to sign in and recover messages

For people who already have an account, I built a one-time QR or manual activation flow. It combines native Matrix login with an encrypted recovery envelope using AES-256-GCM. Access to the envelope is bound to the authenticated account and device; successful recovery removes it. Normal password login and manual recovery remain available.

In an isolated test I checked token replay, expired requests, requests from the wrong account or device, and wrong-key rejection. A real QR activation then opened the chats with the existing encrypted history readable, without resetting encryption. That demonstrates the tested path, not recovery for every user or an independent cryptographic audit.

## Calls, notifications and what the tests really show

The FluffyGate push gateway uses Firebase Cloud Messaging with event identifiers rather than plaintext message bodies. I checked background notifications on a phone and tested voice and video calls. A browser Wi-Fi session delivered portrait HD video at 720 × 1280, averaging 27.8 frames per second; the final video RTP loss counter was zero in that run.

Mobile-network video was less stable. STUN over UDP and TLS worked, but the isolated forced TURN relay test timed out. Synthetic encrypted audio/video worked in normal ICE mode; this does not establish end-to-end media encryption for every real client. I keep these findings separate from the successful message recovery test.

## Monitoring, backups and recovery

The stack now contains 7 containers. Prometheus collects server and application metrics, and the Grafana dashboard has 74 elements with 17 dedicated alert rules for BiXssenger. I verified the Telegram receiver and rule queries, but did not simulate every alert condition or delivery failure.

Encrypted Restic archives are pulled to the NAS. I restored an earlier archive in an isolated Docker environment, checked the database and media, and opened the recovered encrypted history in a separate client without interrupting the live service. The newer archive includes Android release 0.2.1 and the activation/push components; the full repository read check and restored archive hash comparison passed. A full isolated start of that expanded stack and the first scheduled backup containing the latest release still need verification.

The service is already in private use. My next work is deliberately narrower: scheduled backup and restore checks, real external relay and mobile-call tests, additional device recovery, and a physical WAN failover exercise for the management tunnel. I do not publish account details, live service endpoints, operational keys or private configuration in this portfolio.

[Full illustrated article](../docs/pages/bixssenger.html)

[How the VPS tunnel recovers →](../docs/pages/gateway-automation.html) · [NAS operations →](../docs/pages/nas-services-operations.html)
