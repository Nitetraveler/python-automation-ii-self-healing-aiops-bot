# Security and Operational Limitations

**Author: Tariq Hussain**

## Verified Controls

- Strict configuration validation.
- Dry-run protection by default.
- Docker container label allowlisting.
- Five-minute restart cooldown.
- Rolling hourly restart budget.
- Atomic state-file replacement.
- Incident deduplication.
- Webhook firing-alert filtering.
- Request-size limits and peer-IP restrictions.
- Thread serialization within the webhook process.
- Pipeline post-restart health verification.

## Limitations

Docker socket access is effectively root-equivalent.

The webhook binds to all IPv4 interfaces. Source-IP filtering
is not equivalent to strong authentication.

Production deployment would require authenticated and encrypted
notifications, least-privilege remediation infrastructure,
network controls and durable auditing.

Atomic state replacement does not provide cross-process
transactional locking.

Polling and webhook execution were tested separately.

A successful restart does not establish permanent root-cause
resolution.

Historical statistical baselines can adapt to sustained faults.

## Publication Hygiene

Never publish access tokens, credentials, private keys, cloud
secrets, private recovery archives or unnecessary host metadata.

Raw operational evidence and remediation state remain private
by default.
