import json
from decimal import Decimal
from unittest.mock import MagicMock, patch
from backend import app


def test_lambda_handler_increments_and_returns_int():
    mock_table = MagicMock()
    mock_table.update_item.return_value = {
        "Attributes": {"count": Decimal("42")}
    }

    with patch("backend.app.get_table", return_value=mock_table):
        result = app.lambda_handler({}, None)

    assert result["statusCode"] == 200
    body = json.loads(result["body"])
    assert body["count"] == 42
    assert isinstance(body["count"], int)
    mock_table.update_item.assert_called_once()