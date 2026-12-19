import pytest
from click.testing import CliRunner
from pytest_mock import MockerFixture

from lunchmoney_venmo_track.cli import cli
from lunchmoney_venmo_track.venmo import RemainingBalanceError


def test_cli_help() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Automatically cash-out your Venmo balance" in result.output


def test_cli_missing_args(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VENMO_API_TOKEN", raising=False)
    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code != 0
    assert "Missing option '--token'" in result.output


def test_cli_success(mocker: MockerFixture) -> None:
    """Test successful CLI run with mocks."""
    mock_process = mocker.patch("lunchmoney_venmo_track.cli.process_venmo_transactions")
    mocker.patch("lunchmoney_venmo_track.cli.send_heartbeat")

    # Mock sys.stdin.isatty to avoid internet check
    mocker.patch("sys.stdin.isatty", return_value=True)

    runner = CliRunner()
    result = runner.invoke(
        cli, ["--token", "mytoken", "--allow-remaining", "--dry-run"]
    )

    assert result.exit_code == 0
    mock_process.assert_called_once()
    args = mock_process.call_args[1]
    assert args["token"] == "mytoken"
    assert args["dry_run"] is True
    assert args["allow_remaining"] is True


def test_cli_skips_heartbeat_on_remaining_balance_error(
    mocker: MockerFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HEARTBEAT_URL", "http://uptime.lan/api/push/test")
    mocker.patch(
        "lunchmoney_venmo_track.cli.process_venmo_transactions",
        side_effect=RemainingBalanceError(
            "Remaining balance of $13.56 cannot be matched to transactions"
        ),
    )
    mock_heartbeat = mocker.patch("lunchmoney_venmo_track.cli.send_heartbeat")
    mocker.patch("sys.stdin.isatty", return_value=True)

    runner = CliRunner()
    result = runner.invoke(cli, ["--token", "mytoken"])

    assert result.exit_code != 0
    mock_heartbeat.assert_not_called()
    assert "All Venmo transactions processed successfully!" not in result.output


def test_cli_env_vars(mocker: MockerFixture) -> None:
    """Test CLI picks up environment variables."""
    mock_process = mocker.patch("lunchmoney_venmo_track.cli.process_venmo_transactions")
    mocker.patch("sys.stdin.isatty", return_value=True)

    runner = CliRunner()
    env = {"VENMO_API_TOKEN": "envtoken", "TRANSACTION_DB": "envdb.db"}

    result = runner.invoke(cli, [], env=env)

    assert result.exit_code == 0
    mock_process.assert_called_once()
    assert mock_process.call_args[1]["token"] == "envtoken"
    assert mock_process.call_args[1]["db_path"] == "envdb.db"


def test_cli_get_access_token_with_options(mocker: MockerFixture) -> None:
    mock_get_token = mocker.patch("lunchmoney_venmo_track.cli.Client.get_access_token")
    mock_get_token.return_value = "generated_test_token"

    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "get-access-token",
            "--username",
            "test_user",
            "--password",
            "test_pass",
            "--device-id",
            "test_device",
        ],
    )

    assert result.exit_code == 0
    mock_get_token.assert_called_once_with(
        username="test_user",
        password="test_pass",
        device_id="test_device",
    )
    assert "generated_test_token" in result.output


def test_cli_get_access_token_prompt(mocker: MockerFixture) -> None:
    mock_get_token = mocker.patch("lunchmoney_venmo_track.cli.Client.get_access_token")
    mock_get_token.return_value = "prompted_token"

    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["get-access-token"],
        input="test_user@example.com\nsecret_password\n",
    )

    assert result.exit_code == 0
    mock_get_token.assert_called_once_with(
        username="test_user@example.com",
        password="secret_password",
    )
    assert "prompted_token" in result.output
