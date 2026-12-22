class FakeNLPModel:
    version = "mock-nlp-0"
    is_mock = True

    def classify(self, text: str) -> float:
        return 0.34  # "probability of textual fraud"
