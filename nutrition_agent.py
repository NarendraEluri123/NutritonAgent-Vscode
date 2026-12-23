from ibm_config import ask_granite, create_model_inference


class NutritionAgent:
    """One reusable agent that sends nutrition prompts to IBM Granite."""

    def __init__(self) -> None:
        self._model = None

    def answer(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("The prompt cannot be empty.")

        if self._model is None:
            self._model = create_model_inference()

        return ask_granite(self._model, prompt)
