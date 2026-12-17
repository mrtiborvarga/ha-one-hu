"""Account-level device helpers for One Hungary Unofficial."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.util import slugify

from .const import DOMAIN
from .coordinator import OneDataUpdateCoordinator


def account_identifier(
    coordinator: OneDataUpdateCoordinator,
) -> tuple[str, str]:
    """Return the unique account device identifier."""
    primary_account = coordinator.data.get(
        "primary_account",
        {},
    )

    account_id = str(
        primary_account.get("id")
        or primary_account.get("individualId")
        or "unknown"
    )

    return DOMAIN, f"account_{account_id}"

def account_key(
    coordinator: OneDataUpdateCoordinator,
) -> str:
    """Return a stable account key for entity unique IDs."""
    return account_identifier(coordinator)[1]

def account_device_name(
    coordinator: OneDataUpdateCoordinator,
) -> str:
    """Return the account-level device name."""
    primary_account = coordinator.data.get(
        "primary_account",
        {},
    )

    account_title = primary_account.get("title")

    if account_title:
        return f"One Hungary ({account_title})"

    return "One Hungary"


def account_device_info(
    coordinator: OneDataUpdateCoordinator,
) -> DeviceInfo:
    """Return account-level device information."""
    return DeviceInfo(
        identifiers={account_identifier(coordinator)},
        name=account_device_name(coordinator),
        manufacturer="One Hungary",
        model="One Hungary account",
        configuration_url="https://www.one.hu",
    )


def subscription_device_info(
    coordinator: OneDataUpdateCoordinator,
    msisdn: str,
) -> DeviceInfo:
    """Return device information for a mobile subscription."""
    return DeviceInfo(
        identifiers={(DOMAIN, msisdn)},
        name=f"One Hungary {msisdn}",
        manufacturer="One Hungary",
        model="Mobile subscription",
    )


def async_register_devices(
    hass: HomeAssistant,
    entry: ConfigEntry,
    coordinator: OneDataUpdateCoordinator,
) -> None:
    """Create the account device and link subscription devices to it.

    ``via_device`` (identifier tuple) is deprecated; the parent has to be
    referenced by its device registry id (``via_device_id``) instead, so the
    account device must exist before the subscription devices are created.
    """
    registry = dr.async_get(hass)

    account = registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={account_identifier(coordinator)},
        name=account_device_name(coordinator),
        manufacturer="One Hungary",
        model="One Hungary account",
        configuration_url="https://www.one.hu",
    )

    msisdns = set(coordinator.data.get("service_by_msisdn", {})) | set(
        coordinator.data.get("usage_by_msisdn", {})
    )
    for msisdn in msisdns:
        registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, msisdn)},
            name=f"One Hungary {msisdn}",
            manufacturer="One Hungary",
            model="Mobile subscription",
            via_device_id=account.id,
        )


def account_entity_id(
    coordinator: OneDataUpdateCoordinator,
    domain: str,
    key: str,
) -> str:
    """Return a fixed entity ID for an account-level entity.

    Set explicitly so Home Assistant does not prepend the device's area
    name when an entity is added to a device that already has an area.
    """
    return f"{domain}.{slugify(account_device_name(coordinator))}_{key}"


def subscription_entity_id(
    domain: str,
    msisdn: str,
    key: str,
) -> str:
    """Return a fixed entity ID for a subscription-level entity."""
    return f"{domain}.one_hungary_{msisdn}_{key}"
