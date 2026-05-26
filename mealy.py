from __future__ import annotations

import logging
from dataclasses import dataclass
from functools import wraps
from typing import Callable, Dict, Generic, Iterable, List, Tuple, TypeVar
from typing import ParamSpec


State = TypeVar("State")
Event = TypeVar("Event")
Output = TypeVar("Output")
Return = TypeVar("Return")
Params = ParamSpec("Params")

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


@dataclass(frozen=True)
class Transition(Generic[State, Event, Output]):
    source: State
    event: Event
    target: State
    output: Output


@dataclass(frozen=True)
class TraceRecord(Generic[State, Event, Output]):
    source: State
    event: Event
    target: State
    output: Output


def validate_not_none(
    func: Callable[Params, Return],
) -> Callable[Params, Return]:
    @wraps(func)
    def wrapper(*args: Params.args, **kwargs: Params.kwargs) -> Return:
        for value in args[1:]:
            if value is None:
                raise ValueError("FSM values must not be None")

        for value in kwargs.values():
            if value is None:
                raise ValueError("FSM values must not be None")

        return func(*args, **kwargs)

    return wrapper


class MealyMachine(Generic[State, Event, Output]):
    def __init__(self, initial_state: State) -> None:
        if initial_state is None:
            raise ValueError("Initial state must not be None")

        self.initial_state = initial_state
        self.current_state = initial_state
        self._transitions: Dict[
            Tuple[State, Event],
            Transition[State, Event, Output],
        ] = {}
        self._trace: List[TraceRecord[State, Event, Output]] = []

    @validate_not_none
    def transition(
        self,
        source: State,
        event: Event,
        target: State,
        output: Output,
    ) -> MealyMachine[State, Event, Output]:
        key = (source, event)

        if key in self._transitions:
            raise ValueError(f"Duplicate transition: {source} + {event}")

        self._transitions[key] = Transition(
            source=source,
            event=event,
            target=target,
            output=output,
        )

        return self

    @validate_not_none
    def step(self, event: Event) -> Output:
        key = (self.current_state, event)

        if key not in self._transitions:
            raise ValueError(
                f"No transition from state {self.current_state} "
                f"by event {event}"
            )

        transition = self._transitions[key]

        record = TraceRecord(
            source=transition.source,
            event=transition.event,
            target=transition.target,
            output=transition.output,
        )

        self._trace.append(record)
        self.current_state = transition.target

        logger.info(
            "%s --%s/%s--> %s",
            record.source,
            record.event,
            record.output,
            record.target,
        )

        return transition.output

    def run(self, events: Iterable[Event]) -> List[Output]:
        outputs: List[Output] = []

        for event in events:
            outputs.append(self.step(event))

        return outputs

    def run_with_trace(
        self,
        events: Iterable[Event],
    ) -> Tuple[List[Output], List[TraceRecord[State, Event, Output]]]:
        outputs = self.run(events)
        return outputs, self.trace()

    def reset(self) -> None:
        self.current_state = self.initial_state
        self._trace.clear()

    def trace(self) -> List[TraceRecord[State, Event, Output]]:
        return list(self._trace)

    def states(self) -> List[State]:
        result = {self.initial_state}

        for transition in self._transitions.values():
            result.add(transition.source)
            result.add(transition.target)

        return list(result)

    def events(self) -> List[Event]:
        return list({event for _, event in self._transitions.keys()})

    def transitions(self) -> List[Transition[State, Event, Output]]:
        return list(self._transitions.values())

    def to_markdown_table(self) -> str:
        lines = [
            "| Source state | Event | Target state | Output |",
            "|---|---|---|---|",
        ]

        for transition in self.transitions():
            lines.append(
                f"| {transition.source} | {transition.event} | "
                f"{transition.target} | {transition.output} |"
            )

        return "\n".join(lines)

    def trace_to_markdown_table(self) -> str:
        lines = [
            "| Source state | Event | Target state | Output |",
            "|---|---|---|---|",
        ]

        for record in self._trace:
            lines.append(
                f"| {record.source} | {record.event} | "
                f"{record.target} | {record.output} |"
            )

        return "\n".join(lines)

    def to_dot(self) -> str:
        lines = ["digraph MealyMachine {"]

        for transition in self.transitions():
            lines.append(
                f'    "{transition.source}" -> "{transition.target}" '
                f'[label="{transition.event}/{transition.output}"];'
            )

        lines.append("}")
        return "\n".join(lines)


def traffic_light_example() -> MealyMachine[str, str, str]:
    return (
        MealyMachine[str, str, str]("RED")
        .transition("RED", "timer", "GREEN", "cars_go")
        .transition("GREEN", "timer", "YELLOW", "prepare_to_stop")
        .transition("YELLOW", "timer", "RED", "cars_stop")
        .transition("RED", "button", "PED_GREEN", "pedestrians_go")
        .transition("PED_GREEN", "timer", "RED", "pedestrians_stop")
        .transition("GREEN", "emergency", "RED", "emergency_stop")
        .transition("YELLOW", "emergency", "RED", "emergency_stop")
        .transition("PED_GREEN", "emergency", "RED", "emergency_stop")
    )


if __name__ == "__main__":
    machine = traffic_light_example()

    outputs, trace = machine.run_with_trace(
        ["timer", "timer", "timer", "button", "timer"]
    )

    print("Outputs:")
    print(outputs)

    print("\nTrace:")
    for record in trace:
        print(
            f"{record.source} --{record.event}/"
            f"{record.output}--> {record.target}"
        )

    print("\nTransitions:")
    print(machine.to_markdown_table())

    print("\nTrace table:")
    print(machine.trace_to_markdown_table())

    print("\nGraphViz DOT:")
    print(machine.to_dot())
