"""icons.json: every sensor has an icon, and none is left without a sensor."""

from __future__ import annotations

import json
from pathlib import Path

from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.core import HomeAssistant
from homeassistant.helpers.icon import async_get_icons

from .conftest import setup_entry
from custom_components.kraichtal_wetter import sensor
from custom_components.kraichtal_wetter.const import DOMAIN

_COMPONENT = Path(sensor.__file__).parent


def test_every_sensor_has_an_icon() -> None:
    icons = json.loads((_COMPONENT / "icons.json").read_text())["entity"]["sensor"]
    names = json.loads((_COMPONENT / "translations" / "de.json").read_text())["entity"]["sensor"]

    assert set(icons) == set(names)


async def test_home_assistant_loads_the_icons(
    hass: HomeAssistant, config_entry: MockConfigEntry, mock_api
) -> None:
    await setup_entry(hass, config_entry)

    icons = await async_get_icons(hass, "entity", {DOMAIN})
    assert icons[DOMAIN]["sensor"]["temp"] == {"default": "mdi:thermometer"}
