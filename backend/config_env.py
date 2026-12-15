"""Environment-specific configuration profiles (development, staging, production)."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class EnvironmentProfile:
    name: str
    debug: bool
    log_level: str


PROFILES = {
    "development": EnvironmentProfile(name="development", debug=True, log_level="DEBUG"),
    "staging": EnvironmentProfile(name="staging", debug=False, log_level="INFO"),
    "production": EnvironmentProfile(name="production", debug=False, log_level="WARNING"),
}


def get_environment_profile() -> EnvironmentProfile:
    env = os.getenv("APP_ENV", "development").lower()
    return PROFILES.get(env, PROFILES["development"])
