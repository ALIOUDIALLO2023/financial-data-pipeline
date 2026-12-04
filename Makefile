install:
	python -m pip install -r requirements.txt

run:
	python src/run_pipeline.py

validate:
	python -m pytest -q

clean:
	python -c "import shutil; shutil.rmtree('data/raw', ignore_errors=True); shutil.rmtree('data/processed', ignore_errors=True); print('Generated data removed')"
