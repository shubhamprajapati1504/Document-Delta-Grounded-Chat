.PHONY: demo eval chat chat-gemini ui test markup
demo:
	python scripts/generate_samples.py
	python -m src.cli compare --base data/samples/native/rev-a.pdf --revised data/samples/native/rev-b.pdf --out artifacts/demo
eval:
	python scripts/generate_samples.py
	python -m eval.run_eval
chat:
	python -m src.cli chat --base data/samples/native/rev-a.pdf --revised data/samples/native/rev-b.pdf --out artifacts/demo
chat-gemini:
	python -m src.cli chat --base data/samples/native/rev-a.pdf --revised data/samples/native/rev-b.pdf --out artifacts/gemini-demo --llm
ui:
	streamlit run app.py
markup:
	python -m src.cli compare --base data/samples/native/rev-a.pdf --revised data/samples/native/rev-b.pdf --out artifacts/demo
test:
	python -m unittest discover -s tests -v
