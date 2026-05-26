from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from mealy import MealyMachine, traffic_light_example


def test_simple_mealy_machine() -> None:
    machine = (
        MealyMachine[str, str, str]("A")
        .transition("A", "x", "B", "out1")
        .transition("B", "y", "A", "out2")
    )

    outputs, trace = machine.run_with_trace(["x", "y"])

    assert outputs == ["out1", "out2"]
    assert machine.current_state == "A"
    assert len(trace) == 2
    assert trace[0].source == "A"
    assert trace[0].event == "x"
    assert trace[0].target == "B"
    assert trace[0].output == "out1"


def test_traffic_light_example() -> None:
    machine = traffic_light_example()

    outputs, trace = machine.run_with_trace(["timer", "timer", "timer"])

    assert outputs == [
        "cars_go",
        "prepare_to_stop",
        "cars_stop",
    ]
    assert machine.current_state == "RED"
    assert len(trace) == 3


def test_duplicate_transition_is_error() -> None:
    machine = MealyMachine[str, str, str]("A")
    machine.transition("A", "x", "B", "out1")

    with pytest.raises(ValueError):
        machine.transition("A", "x", "C", "out2")


def test_unknown_transition_is_error() -> None:
    machine = MealyMachine[str, str, str]("A")

    with pytest.raises(ValueError):
        machine.step("unknown")


def test_none_initial_state_is_error() -> None:
    with pytest.raises(ValueError):
        MealyMachine[Any, str, str](None)


def test_none_transition_value_is_error() -> None:
    machine = MealyMachine[str, Any, str]("A")
    bad_event: Any = None

    with pytest.raises(ValueError):
        machine.transition("A", bad_event, "B", "out")


def test_reset() -> None:
    machine = (
        MealyMachine[str, str, str]("A")
        .transition("A", "x", "B", "out")
    )

    machine.step("x")
    assert machine.current_state == "B"
    assert len(machine.trace()) == 1

    machine.reset()

    assert machine.current_state == "A"
    assert machine.trace() == []


def test_empty_input_sequence() -> None:
    machine = traffic_light_example()

    outputs, trace = machine.run_with_trace([])

    assert outputs == []
    assert trace == []
    assert machine.current_state == "RED"


def test_markdown_table() -> None:
    machine = traffic_light_example()
    table = machine.to_markdown_table()

    assert "| Source state | Event | Target state | Output |" in table
    assert "RED" in table
    assert "timer" in table
    assert "cars_go" in table


def test_trace_markdown_table() -> None:
    machine = traffic_light_example()
    machine.run(["timer"])

    table = machine.trace_to_markdown_table()

    assert "RED" in table
    assert "GREEN" in table
    assert "cars_go" in table


def test_dot_output() -> None:
    machine = traffic_light_example()
    dot = machine.to_dot()

    assert dot.startswith("digraph MealyMachine")
    assert "RED" in dot
    assert "GREEN" in dot
    assert "timer/cars_go" in dot


@given(st.lists(st.sampled_from(["timer"]), min_size=0, max_size=50))
def test_timer_cycle_property(events: list[str]) -> None:
    machine = (
        MealyMachine[str, str, str]("RED")
        .transition("RED", "timer", "GREEN", "cars_go")
        .transition("GREEN", "timer", "YELLOW", "prepare_to_stop")
        .transition("YELLOW", "timer", "RED", "cars_stop")
    )

    outputs, trace = machine.run_with_trace(events)

    assert len(outputs) == len(events)
    assert len(trace) == len(events)

    expected_states = ["RED", "GREEN", "YELLOW"]
    assert machine.current_state == expected_states[len(events) % 3]


@given(st.lists(st.sampled_from(["timer"]), min_size=0, max_size=30))
def test_timer_cycle_outputs_property(events: list[str]) -> None:
    machine = (
        MealyMachine[str, str, str]("RED")
        .transition("RED", "timer", "GREEN", "cars_go")
        .transition("GREEN", "timer", "YELLOW", "prepare_to_stop")
        .transition("YELLOW", "timer", "RED", "cars_stop")
    )

    outputs = machine.run(events)

    expected_cycle = [
        "cars_go",
        "prepare_to_stop",
        "cars_stop",
    ]

    expected_outputs = [
        expected_cycle[index % 3]
        for index in range(len(events))
    ]

    assert outputs == expected_outputs
