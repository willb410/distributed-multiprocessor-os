# Distributed Multiprocessor Bank (gRPC)

An implementation of a distributed banking model using gRPC to demonstrate message passing, logical clocks, and client-centric consistency guarantees. This repo contains modules which start gRPC branch servers and clients that send deposits/withdrawals/queries based on JSON-driven inputs.

---

## Modules

### `grpc/`
**Purpose:** gRPC demo where each customer talks to its corresponding branch process and records responses.

**Input / Output:** `test_input.json` (sample input) → `output.json` (per-customer `recv` messages, includes query results).

**How to run:**

```bash
cd grpc
python main.py -p ./test_input.json
```

**Notes:** Each branch binds to `localhost:{50050 + id}` (e.g., ID 1 → port 50051).

---

### `logical_clocks/`
**Purpose:** Demonstrates logical clocks and event ordering across clients and branches using the Lamport timestamp algorithm.

**Input / Output:** `test_input.json` → `output.json` containing `Part 1` (client-sent events), `Part 2` (branch-received events), and `Part 3` (merged, clock-ordered events).

**How to run:**

```bash
cd logical_clocks
python main.py -p ./test_input.json
```

---

### `client_centric_consistency/`
**Purpose:** Illustrates client-centric consistency guarantees using Monotonic Writes and Read Your Writes models. Utilizes a writeset propagation mechanism between branches.

**Input / Output:** Example inputs: `monotonic_writes_input.json`, `read_your_writes_input.json` → outputs like `monotonic_writes_output.json` and `read_your_writes_output.json` showing client-observed results.

**How to run:**

```bash
cd client_centric_consistency
python main.py -p ./monotonic_writes_input.json
python main.py -p ./read_your_writes_input.json
```

**Notes:** Customers attach their `writeset` to requests; branches apply missing writes and propagate updates to other branches to ensure the intended consistency properties.

Each module includes compiled gRPC stubs (`bank_pb2.py`, `bank_pb2_grpc.py`) and a `bank.proto` file defining the RPC interface.