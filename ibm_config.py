import os
from dataclasses import dataclass

from dotenv import load_dotenv
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.wml_client_error import WMLClientError


load_dotenv()

REQUIRED_SETTINGS = {
    "WATSONX_API_KEY": "your IBM Cloud API key",
    "WATSONX_PROJECT_ID": "your watsonx.ai project ID",
    "WATSONX_URL": "your regional watsonx.ai URL",
    "WATSONX_MODEL_ID": "your IBM Granite model ID",
}


class ConfigurationError(ValueError):
    """Raised when required IBM watsonx.ai settings are missing."""


class WatsonxRequestError(RuntimeError):
    """Raised when the IBM watsonx.ai SDK rejects or cannot complete a request."""


@dataclass(frozen=True)
class WatsonxSettings:
    api_key: str
    project_id: str
    url: str
    model_id: str


def get_settings() -> WatsonxSettings:
    """Load required values from .env or the process environment."""
    values = {name: os.getenv(name, "").strip() for name in REQUIRED_SETTINGS}
    missing = [
        f"{name} ({description})"
        for name, description in REQUIRED_SETTINGS.items()
        if not values[name]
    ]
    if missing:
        names = ", ".join(missing)
        raise ConfigurationError(
            f"IBM watsonx.ai is not configured. Add these values to NutriWise_AI\\.env: {names}"
        )
    if "granite" not in values["WATSONX_MODEL_ID"].casefold():
        raise ConfigurationError(
            "WATSONX_MODEL_ID must be the ID of an IBM Granite foundation model."
        )

    return WatsonxSettings(
        api_key=values["WATSONX_API_KEY"],
        project_id=values["WATSONX_PROJECT_ID"],
        url=values["WATSONX_URL"],
        model_id=values["WATSONX_MODEL_ID"],
    )


def create_model_inference() -> ModelInference:
    """Create the official IBM SDK inference client for the configured Granite model."""
    settings = get_settings()
    try:
        return ModelInference(
            model_id=settings.model_id,
            credentials={"apikey": settings.api_key, "url": settings.url},
            project_id=settings.project_id,
            params={"max_tokens": 1800, "temperature": 0.4},
        )
    except (WMLClientError, ValueError) as error:
        raise WatsonxRequestError(f"Could not initialize the IBM model: {error}") from error


def ask_granite(model: ModelInference, prompt: str) -> str:
    """Send a prompt to Granite using watsonx.ai chat inference."""
    try:
        response = model.chat(
            messages=[{"role": "user", "content": prompt}],
        )
    except (WMLClientError, ValueError) as error:
        raise WatsonxRequestError(f"IBM Granite generation failed: {error}") from error

    try:
        answer = response["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as error:
        raise WatsonxRequestError(
            "IBM watsonx.ai returned an unexpected chat response."
        ) from error

    if not isinstance(answer, str) or not answer.strip():
        raise WatsonxRequestError("IBM watsonx.ai returned an empty response.")
    return answer.strip()


def test_connection() -> str:
    """Send one short real request to confirm IBM credentials and model access."""
    model = create_model_inference()
    return ask_granite(
        model,
        "Reply with the words: NutriWise IBM connection successful.",
    )


if __name__ == "__main__":
    try:
        print(test_connection())
    except (ConfigurationError, WatsonxRequestError) as error:
        raise SystemExit(str(error)) from error
