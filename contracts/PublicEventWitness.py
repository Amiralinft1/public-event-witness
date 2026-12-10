# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
import json


class PublicEventWitness(gl.Contract):
    phase: str
    event_description: str
    source_url: str
    expected_phrase: str

    observation_count: u256
    observed_count: u256
    not_observed_count: u256
    unclear_count: u256

    history: DynArray[str]

    def __init__(self):
        self.phase = "UNREGISTERED"
        self.event_description = ""
        self.source_url = ""
        self.expected_phrase = ""

        self.observation_count = u256(0)
        self.observed_count = u256(0)
        self.not_observed_count = u256(0)
        self.unclear_count = u256(0)

    @gl.public.write
    def register_event(
        self,
        event_description: str,
        source_url: str,
        expected_phrase: str,
    ) -> str:
        if self.phase != "UNREGISTERED":
            raise gl.vm.UserError("An event is already registered.")

        description = event_description.strip()
        url = source_url.strip()
        phrase = expected_phrase.strip()

        if len(description) < 10 or len(description) > 500:
            raise gl.vm.UserError(
                "Event description must be between 10 and 500 characters."
            )

        if len(url) < 12 or len(url) > 500 or not url.startswith("https://"):
            raise gl.vm.UserError("Source URL must be an HTTPS URL.")

        if len(phrase) < 3 or len(phrase) > 200:
            raise gl.vm.UserError(
                "Expected phrase must be between 3 and 200 characters."
            )

        self.event_description = description
        self.source_url = url
        self.expected_phrase = phrase
        self.phase = "ACTIVE"

        return self.phase

    @gl.public.write
    def witness_source(self) -> str:
        if self.phase == "UNREGISTERED":
            raise gl.vm.UserError("Register an event before witnessing its source.")

        url = str(self.source_url)
        phrase = str(self.expected_phrase).lower()

        def observe_phrase() -> str:
            response = gl.nondet.web.get(url)
            page_text = response.body.decode("utf-8")[:50000].lower()

            if not page_text.strip():
                return "UNCLEAR"

            if phrase in page_text:
                return "OBSERVED"

            return "NOT_OBSERVED"

        outcome = gl.eq_principle.strict_eq(observe_phrase)

        self.observation_count = self.observation_count + u256(1)

        if outcome == "OBSERVED":
            self.observed_count = self.observed_count + u256(1)
        elif outcome == "NOT_OBSERVED":
            self.not_observed_count = self.not_observed_count + u256(1)
        else:
            self.unclear_count = self.unclear_count + u256(1)
            outcome = "UNCLEAR"

        if self.observed_count > u256(0) and self.not_observed_count > u256(0):
            self.phase = "CONFLICTED"
        elif self.observed_count > u256(0):
            self.phase = "OBSERVED"
        elif self.not_observed_count > u256(0):
            self.phase = "NOT_OBSERVED"
        else:
            self.phase = "ACTIVE"

        self.history.append(json.dumps({
            "observation": str(int(self.observation_count)),
            "outcome": outcome,
            "observer": gl.message.sender_address.as_hex.lower(),
        }, sort_keys=True))

        return json.dumps({
            "outcome": outcome,
            "phase": self.phase,
            "observation_count": str(int(self.observation_count)),
            "observed_count": str(int(self.observed_count)),
            "not_observed_count": str(int(self.not_observed_count)),
            "unclear_count": str(int(self.unclear_count)),
        }, sort_keys=True)

    @gl.public.view
    def get_state(self) -> str:
        return json.dumps({
            "phase": self.phase,
            "event_description": self.event_description,
            "source_url": self.source_url,
            "expected_phrase": self.expected_phrase,
            "observation_count": str(int(self.observation_count)),
            "observed_count": str(int(self.observed_count)),
            "not_observed_count": str(int(self.not_observed_count)),
            "unclear_count": str(int(self.unclear_count)),
        }, sort_keys=True)

    @gl.public.view
    def get_history_count(self) -> str:
        return str(len(self.history))

    @gl.public.view
    def get_history_entry(self, index: u256) -> str:
        if index >= u256(len(self.history)):
            raise gl.vm.UserError("History index is out of range.")

        return self.history[index]
