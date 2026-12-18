# Private dashboard

The optional Compose override removes host port bindings from all paper
services. Only the gateway joins the existing Traefik network. Use a recent
Compose version with support for !reset. Configure the HTTPS entry point
and certificate on the proxy, and redirect HTTP to HTTPS.

Set PRIVATE_HOST to the exact lowercase hostname and INGRESS_NETWORK to
the proxy network in the deployment environment. Use both Compose files
for every server operation.

The verifier file at /opt/quant-private/verifier contains the hex encoding
of a random 16-byte salt followed by the 64-byte scrypt digest. Provision
it from a trusted terminal outside the checkout. Use a unique random
password stored in a password manager.

```sh
python -c 'from getpass import getpass; from secrets import token_bytes; from gateway.app import password_hash; s=token_bytes(16); p=getpass(); assert len(p)>=24; print((s+password_hash(p,s)).hex())'
```

Restrict the parent directory to the administrator and grant only container
UID 10001 read access to the file. Recreate the gateway after rotation.
One process holds opaque sessions in memory for up to twelve hours.
Restarting it invalidates all sessions. The single account has a shared
limit of ten failed attempts in five minutes. The gateway accepts same-origin
form posts and adds no-store and noindex headers. Only the sign-in form
and robots policy are public.

```sh
docker compose -f compose.paper.yaml -f compose.private.yaml up -d --build --wait
```

Run the gateway tests from the project root with Flask and flask-sock installed.

```sh
python -m unittest gateway.test_gateway
```

Build the private frontend with Node 22 in `gateway/ui` using `npm ci`
and `npm run build`. The gateway image builds these assets in a separate
stage. Keep a single threaded worker process for in-memory sessions.
Forward WebSocket upgrades for `/stream` through the HTTPS proxy.
The installable app requires a connection and stores no offline snapshots.

To update the private interface while experiments continue, use
`docker compose -f compose.paper.yaml -f compose.private.yaml up -d --build --no-deps --wait gateway`.

## Private account observations

The single-user gateway supports one Bybit EU, one Bybit Global and one
Hyperliquid main account plus one of its subaccounts concurrently.
The dashboard hides Bybit EU while preserving its stored account and plans.
Set ACCOUNT_MASTER from an independent
Fernet key in the runtime secret store. Keep this key separate from the
encrypted volume. Mount a dedicated persistent directory at ACCOUNT_DIR
(default /run/connections), mode 0700 owned by UID 10001. Set ACCOUNT_IP to
the verified public egress IPv4. Without a master key the endpoint fails closed.
Keep request bodies out of logs at every proxy. TLS terminates at the proxy.
Losing the master key requires reconnecting accounts with a fresh store.

In Handelskonten, restrict a system-generated HMAC key to the displayed IP.
Prefer read-only access. A write key scoped exclusively to spot or contract
trading is also accepted. This increases the impact of a credential leak.
The gateway signs only key inspection and balance reads. Enter only a public
address for Hyperliquid. Testing requires a session and saves nothing.
Connect rechecks access after password confirmation. The dashboard reads Unified USDC
wallet balances or Hyperliquid spot USDC on demand with a two-minute cache.
An empty spot balance does not prove wallet ownership. Disconnect removes
the local entry. Revoke the corresponding key separately on Bybit.
No account data enters the paper workers or authorizes orders.

MetaMask can supply the public main address through eth_requestAccounts.
Manual address entry remains available. Quant checks the account role and
lists existing subaccounts from Hyperliquid. A missing main address can
still run a virtual plan. Create eligible subaccounts on Hyperliquid.
The separate Agent control checks a public agent address against its
master via userRole. This verifies the association only. It does not
establish wallet ownership, grant signing authority or limit the agent
to a particular subaccount. Removing the association in Quant leaves the
exchange approval intact. Never enter private keys or recovery phrases.

## Account paper plans

Set PAPER_PLANS=1 in a single gateway worker. Mount the matching p27 and
p28 packages read-only under a common PYTHONPATH directory. Allow public
market reads and GET /paper on wallet-paper:8790. Each linked account can
run one independent USDC perpetual simulation. Both Bybit regions use the
global reference feed. Virtual capital is independent of private balances.
Wallet modes consume new confirmed signals during the P28 observation window.
Technical modes use BTC. Funding uses published rates and observed midpoints.

The position cap applies to the lesser of cash and starting capital. Exchange
minimums can prevent entries. Drawdown locks stop entries and request an exit
at a subsequent executable quote. Gaps, costs and depth can increase losses.
Pausing entries leaves exits active. Changing strategy or capital while flat
starts a new ledger. Disconnecting deletes the linked plan. The encrypted
store retains the latest 20 executions per current plan.

Run gateway.test_connections and gateway.test_plans with gateway dependencies.
