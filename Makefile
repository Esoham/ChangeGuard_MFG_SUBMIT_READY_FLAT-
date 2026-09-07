seed:
	python demo_data/seed_database.py

test:
	python -m pytest -q

eval:
	python -m evals.run_evaluation
	python -m evals.run_changelog_evaluation

demo:
	python -m app.cli EC-1012

packet:
	python -m app.cli EC-1012 --markdown --output demo_data/EC-1012_review_packet.md

verify:
	python scripts/verify_submission.py
