"""Config flow et Options flow pour KNX Telegram Notifier."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

DOMAIN = "knx_telegram_notifier"

CONF_NAME = "name"
CONF_GROUP_ADDRESSES = "group_addresses"
CONF_BOT_TOKEN = "bot_token"
CONF_CHAT_ID = "chat_id"
CONF_PAYLOAD_TRIGGER = "payload_trigger"
CONF_MESSAGE = "message"

CONF_LUX_THRESHOLD_ADDRESS = "lux_threshold_address"
CONF_LUX_NORMAL_VALUE = "lux_normal_value"
CONF_LUX_BYPASS_VALUE = "lux_bypass_value"


def _safe_float(value, default: float) -> float:
  if value is None or value == "":
    return default
  try:
    return float(value)
  except (ValueError, TypeError):
    return default


def _lux_fields(current: dict) -> dict:
  return {
      vol.Optional(
          CONF_LUX_THRESHOLD_ADDRESS,
          default=str(current.get(CONF_LUX_THRESHOLD_ADDRESS, "") or ""),
      ): str,
      vol.Optional(
          CONF_LUX_NORMAL_VALUE,
          default=_safe_float(current.get(CONF_LUX_NORMAL_VALUE), 10.0),
      ): vol.Coerce(float),
      vol.Optional(
          CONF_LUX_BYPASS_VALUE,
          default=_safe_float(current.get(CONF_LUX_BYPASS_VALUE), 65535.0),
      ): vol.Coerce(float),
  }


class KnxTelegramConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
  """Flux de configuration initial."""

  VERSION = 1

  async def async_step_user(self, user_input=None):
    if user_input is not None:
      return self.async_create_entry(
          title=user_input[CONF_NAME], data=user_input
      )

    schema = vol.Schema({
        vol.Required(CONF_NAME, default="Notifier KNX"): str,
        vol.Required(CONF_GROUP_ADDRESSES, default="1/2/10"): str,
        vol.Optional(CONF_BOT_TOKEN, default=""): str,
        vol.Required(CONF_CHAT_ID): str,
        vol.Optional(CONF_PAYLOAD_TRIGGER, default=1): int,
        vol.Optional(
            CONF_MESSAGE, default="🚨 Alarme KNX reçue sur {address}"
        ): str,
        **_lux_fields({}),
    })
    return self.async_show_form(step_id="user", data_schema=schema)

  @staticmethod
  @callback
  def async_get_options_flow(config_entry):
    return KnxTelegramOptionsFlowHandler()


class KnxTelegramOptionsFlowHandler(config_entries.OptionsFlow):
  """Options flow conservant les entrées et entités existantes."""

  async def async_step_init(self, user_input=None):
    if user_input is not None:
      merged = {**self.config_entry.options, **user_input}
      return self.async_create_entry(title="", data=merged)

    current_config = {**self.config_entry.data, **self.config_entry.options}

    schema = vol.Schema({
        vol.Required(
            CONF_GROUP_ADDRESSES,
            default=str(current_config.get(CONF_GROUP_ADDRESSES, "")),
        ): str,
        vol.Optional(
            CONF_BOT_TOKEN,
            default=str(current_config.get(CONF_BOT_TOKEN, "")),
        ): str,
        vol.Required(
            CONF_CHAT_ID, default=str(current_config.get(CONF_CHAT_ID, ""))
        ): str,
        vol.Optional(
            CONF_PAYLOAD_TRIGGER,
            default=int(current_config.get(CONF_PAYLOAD_TRIGGER, 1)),
        ): int,
        vol.Optional(
            CONF_MESSAGE,
            default=str(
                current_config.get(
                    CONF_MESSAGE, "🚨 Alarme KNX reçue sur {address}"
                )
            ),
        ): str,
        **_lux_fields(current_config),
    })

    return self.async_show_form(step_id="init", data_schema=schema)
