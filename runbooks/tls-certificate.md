# TLS certificate failure

**Signals:** certificate has expired, x509, certificate signed by unknown authority, SSL handshake failed, certificate verify failed

## Check
- `openssl s_client -connect HOST:443 -servername HOST | openssl x509 -noout -dates`

## Fix
- Renew the certificate, reload the proxy and install the full chain.
