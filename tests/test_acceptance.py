"""Additional reference cases"""
import pytest
from calculator.calculation import Calculation
from calculator.cli import prepare_command, run
from calculator.commands import LastCommand, HistoryCommand
from calculator.factory import CalculationFactory
from calculator.operations import Operations
from calculator.session import CalculatorSession


@pytest.mark.parametrize("value, options, expected", [
    (8, {"offset": -3, "scale": 2}, 10),
    (8, {"offset": -8}, 0),
    (-2, {"scale": 3}, -6),
    (8, {"offset": -3, "scale": 0}, 0),
])
def test_calibration_order_and_independent_defaults(value, options, expected):
    assert CalculationFactory.create("adjust", value, **options).get_result() == expected


@pytest.mark.parametrize("values, expected", [
    ((-9, -9, -2, -5), 7), ((4.5, -0.5), 5), ((0, 0, 0), 0),
])
def test_span_unsorted_duplicates_and_two_value_boundary(values, expected):
    assert Operations.span(*values) == expected


@pytest.mark.parametrize("text", [
    "adjust 8 offset=1 offset=2", "span 2 5 offset=1",
    "adjust 8 scale=nan", "adjust inf", "last extra",
])
def test_invalid_requests_leave_saved_success_unchanged(text):
    session = CalculatorSession()
    prepare_command("square 4", session).execute()
    before = session.get_history()
    with pytest.raises(ValueError):
        prepare_command(text, session).execute()
    assert session.get_history() == before
    assert LastCommand(session).execute() == "square 4.0 = 16.0000"


def test_deferred_failure_overflow_and_display_do_not_corrupt_history():
    session = CalculatorSession()
    calls = []
    def sensor(value):
        calls.append(value)
        if len(calls) > 1:
            raise AssertionError("A display reran the sensor")
        return value + 0.25
    successful = Calculation([6], sensor)
    assert session.calculate(successful) == 6.25
    before = session.get_history()
    for failed in (CalculationFactory.create("span", 5),
                   CalculationFactory.create("adjust", 1e308, scale=1e308)):
        with pytest.raises(ValueError):
            session.calculate(failed)
        assert session.get_history() == before
    for _ in range(2):
        assert LastCommand(session).execute() == "sensor 6.0 = 6.2500"
        assert HistoryCommand(session).execute() == "sensor 6.0 = 6.2500"
    assert calls == [6.0]
    session.clear()
    assert LastCommand(session).execute() == "History is empty."


def test_csv_and_typed_span_agree_and_reject_bad_rows(tmp_path):
    session = CalculatorSession()
    good = tmp_path / "good.csv"
    good.write_text("value\n7.5\n-1.5\n7.5\n")
    typed = prepare_command("span 7.5 -1.5 7.5", session).execute()
    assert prepare_command(f"csv span {good}", session).execute() == typed
    before = session.get_history()
    for contents in ("other\n3\n", "value\n", "value\n3\nwrong\n",
                     'value\n3\n""\n4\n', "3\n4\n"):
        bad = tmp_path / "bad.csv"
        bad.write_text(contents)
        with pytest.raises(ValueError):
            prepare_command(f"csv span {bad}", session).execute()
        assert session.get_history() == before


@pytest.mark.parametrize("ending", [EOFError, KeyboardInterrupt])
def test_interactive_endings_say_goodbye(monkeypatch, capsys, ending):
    def stop(prompt):
        raise ending()
    monkeypatch.setattr("builtins.input", stop)
    run()
    assert capsys.readouterr().out.endswith("Goodbye!\n")
