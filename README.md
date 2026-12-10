# Public Event Witness

A GenLayer Intelligent Contract prototype that records whether an exact phrase appears in the fetched text of a user-provided public web page.

It does not determine whether an event truly happened. It records a consensus-backed observation about the fetched page.

## How It Works

1. `register_event` stores a short event description, an HTTPS source URL, and an exact phrase to look for. Registration is one-time.
2. `witness_source` independently fetches the source through GenLayer validators.
3. Each validator checks whether the expected phrase appears in the first 50,000 characters of the fetched page text, ignoring letter case.
4. The contract uses strict equality on the small normalized result: `OBSERVED`, `NOT_OBSERVED`, or `UNCLEAR`.
5. After consensus, it updates counters and the phase, then appends an observation record containing the outcome, observer address, and observation number.

## Outcomes and Phases

- `OBSERVED`: the phrase was found in the fetched text.
- `NOT_OBSERVED`: the phrase was not found in the fetched text. This does not prove the event did not happen.
- `UNCLEAR`: the fetched page text was empty.
- `CONFLICTED`: at least one accepted observation found the phrase and at least one did not.
- `ACTIVE`: the event is registered, but no positive or negative observation has been recorded yet.

A failed web fetch may cause the transaction to fail. If consensus is undetermined, contract state is not updated.

## Deployment

- Network: GenLayer StudioNet
- Contract address: [`0x40cd838ff60E8E624fb3762Ea7F5C2719FBe9238`](https://explorer-studio.genlayer.com/address/0x40cd838ff60E8E624fb3762Ea7F5C2719FBe9238)
- Deployment transaction: [View on Explorer](https://explorer-studio.genlayer.com/tx/0xcc0b102121ce1656e1bd11aced4baf916c6e80d8c93d04476fb275cf0237a328)

## Demonstration

The registered source was a NASA page about the Apollo 11 Moon landing. The configured phrase was:

`Neil Armstrong and Buzz Aldrin landed on the Moon`

| Step | Result | Evidence |
| --- | --- | --- |
| Register event and source | `ACTIVE` | [Registration transaction](https://explorer-studio.genlayer.com/tx/0x1902f4413bf78eeb2ea5f74750674362cb850b423531f448c82925256b60ebaf) |
| First source observation | `OBSERVED`, consensus accepted | [Observation transaction](https://explorer-studio.genlayer.com/tx/0x8b96dec71f3ff4f47e515e1320850fb949105fdfa47f39b03ad8ae202f91fefe) |

Read methods confirmed one observation, `OBSERVED` phase, and one history entry. The history entry recorded observation number `1`, the observer address, and outcome `OBSERVED`.

## Limitations

- The URL and phrase are supplied by the user. The contract does not authenticate the publisher or prove that the source is authoritative.
- The contract checks literal phrase presence only. It does not interpret meaning, verify the historical event, or detect misleading context.
- Only the `OBSERVED` outcome has been tested to consensus. `NOT_OBSERVED`, `UNCLEAR`, and `CONFLICTED` remain untested.
- The contract stores the configured phrase and observation outcome, not a full page snapshot, quotation context, or page hash.
- A changing page, blocked request, or different fetched content may affect availability or consensus.
- Any account can register the first event instance. This prototype has no registration access control.
- This is an educational prototype, not an official source-verification or event-certification service.

## Source

The deployed contract source will be published at `contracts/PublicEventWitness.py`.
