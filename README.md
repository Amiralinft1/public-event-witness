# Public Event Witness

A GenLayer Intelligent Contract prototype that records whether an exact phrase appears in the fetched text of a user-provided public web page.

It does not determine whether an event truly happened. It records a consensus-backed observation about the fetched page.

## How It Works

1. `register_event(event_description, source_url, expected_phrase)` stores an event description, an HTTPS URL, and a literal phrase to search for. Registration is one-time.
2. `witness_source()` fetches the configured page through GenLayer's non-deterministic web access.
3. The contract searches the first 50,000 characters of the fetched text for the phrase, ignoring letter case.
4. `gl.eq_principle.strict_eq` requires validators to agree on the normalized result: `OBSERVED`, `NOT_OBSERVED`, or `UNCLEAR`.
5. After consensus, the contract updates counters and phase, then appends an observation record with the result, observer address, and observation number.

## Outcomes and Phases

- `OBSERVED`: the exact phrase was found in the fetched text.
- `NOT_OBSERVED`: the phrase was not found in the fetched text. This does not prove the event did not happen.
- `UNCLEAR`: the fetched page body was empty.
- `CONFLICTED`: accepted observations include both `OBSERVED` and `NOT_OBSERVED`.
- `ACTIVE`: the event is registered, but no positive or negative observation has been recorded.

A failed web request may cause the transaction to fail. If consensus is undetermined, contract state is not updated.

## Contract Methods

- `register_event(event_description, source_url, expected_phrase)` configures the instance once.
- `witness_source()` checks the configured source and records an observation after consensus.
- `get_state()` returns the current configuration, phase, and observation counters.
- `get_history_count()` returns the number of stored observations.
- `get_history_entry(index)` returns a specific observation record.

## Deployment

- Network: GenLayer StudioNet
- Contract address: [`0x40cd838ff60E8E624fb3762Ea7F5C2719FBe9238`](https://explorer-studio.genlayer.com/address/0x40cd838ff60E8E624fb3762Ea7F5C2719FBe9238)
- Deployment transaction: [View on Explorer](https://explorer-studio.genlayer.com/tx/0xcc0b102121ce1656e1bd11aced4baf916c6e80d8c93d04476fb275cf0237a328)
- Source code: [`contracts/PublicEventWitness.py`](https://github.com/Amiralinft1/public-event-witness/blob/main/contracts/PublicEventWitness.py)
- License: [MIT](LICENSE)

## Demonstration

The registered source was a NASA page about the Apollo 11 Moon landing. The configured phrase was:

`Neil Armstrong and Buzz Aldrin landed on the Moon`

| Step | Result | Evidence |
| --- | --- | --- |
| Register event and source | `ACTIVE` | [Registration transaction](https://explorer-studio.genlayer.com/tx/0x1902f4413bf78eeb2ea5f74750674362cb850b423531f448c82925256b60ebaf) |
| First source observation | `OBSERVED`, consensus accepted | [Observation transaction](https://explorer-studio.genlayer.com/tx/0x8b96dec71f3ff4f47e515e1320850fb949105fdfa47f39b03ad8ae202f91fefe) |

Read methods confirmed one observation, `OBSERVED` phase, and one history entry. The stored history entry recorded observation number `1`, the observer address, and outcome `OBSERVED`.

## Limitations

- The URL and phrase are user-provided. The contract does not authenticate the publisher or prove that a source is authoritative.
- The contract checks literal phrase presence only. It does not interpret meaning, verify the historical event, or detect misleading context.
- Only `OBSERVED` has been tested to consensus. `NOT_OBSERVED`, `UNCLEAR`, and `CONFLICTED` remain untested.
- The contract stores the configured phrase and observation outcome, not a full page snapshot, quotation context, or page hash.
- Changing page content, blocked access, or differing fetched responses may affect availability or consensus.
- Any account can register the first event instance. This prototype has no registration access control.
- This is an educational prototype, not an official source-verification or event-certification service.
