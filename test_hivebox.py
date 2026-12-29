"""Test HiveBox Endpoints"""
import datetime as dt
import requests
import pytest
from project import VERSION
from hivebox import print_version
from hivebox import print_temperature
from hivebox import app
from hivebox import client


def test_version():
    """Test /version Endpoint"""
    result = print_version()
    assert result == {"version":VERSION}

class MockResponse:# pylint: disable=too-few-public-methods
    """ Mock The Code """
    @staticmethod
    def json():
        """mock code"""
        return {'sensors':[{'title': 'Temperatur', 'unit': '°C', 'sensorType': 'BME280',
                 'icon': 'osem-thermometer', '_id': '5eba5fbad46fb8001b799789', 
                 'lastMeasurement': {'createdAt': str(dt.datetime.now(tz=dt.UTC)),
                                      'value': '12.15'}}]}
@pytest.mark.usefixtures("valkey")
def test_temperature_mock(monkeypatch):
    """mock code"""
    def mock_get(*_args, **_kwargs):
        return MockResponse()
    monkeypatch.setattr(requests, "get", mock_get)
    result = print_temperature()
    assert "temperature" in result
    assert isinstance(result["temperature"],float)
@pytest.fixture(name="api_link")
def check_api():
    """api test"""
    return app.test_client()


def fake_read(*_args, **_kwargs):
    """Pretend the cache is empty"""
    return None

def fake_write(*_args, **_kwargs):
    """Pretend to save, but do nothing"""
    return None
@pytest.fixture(name="valkey")
def mock_client(monkeypatch):
    """Replace client read and write with fake functions"""
    monkeypatch.setattr(client, "get", fake_read)
    monkeypatch.setattr(client, "set", fake_write)

def test_version_api(api_link):
    """version api test"""
    response = api_link.get("/version")
    assert response.status_code == 200
    assert response.json["version"] == VERSION

def test_metrics_api(api_link):
    """metrics api test"""
    response = api_link.get("/metrics")
    assert response.status_code == 200
    assert "flask_http_request_exceptions_total" in response.text

@pytest.mark.usefixtures("valkey")
def test_temperature_api(api_link,monkeypatch):
    """temperature api test"""
    def mock_get(*_args, **_kwargs):
        return MockResponse()
    monkeypatch.setattr(requests, "get", mock_get)
    response = api_link.get("/temperature")
    assert response.status_code == 200
    assert response.json["temperature"] == 12.15
    assert response.json["status"] == "Good"
