.PHONY: run test clean
run:
	PYTHONPATH=src python -m aegispm.cli --days 504 --accounts 50
test:
	PYTHONPATH=src python -m unittest discover -s tests -v
clean:
	rm -rf outputs
