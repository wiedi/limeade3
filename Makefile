container_name = limeade3-api
build:
	docker compose build
run: build
	docker compose up
shell:
	docker exec -it $(container_name) bash
django-shell:
	docker exec -it $(container_name) ./manage.py shell
test:
	docker exec $(container_name) ./manage.py test
lint:
	docker exec $(container_name) ruff format --check
	docker exec $(container_name) ruff check
format:
	docker exec $(container_name) ruff check --fix-only --select I
	docker exec $(container_name) ruff format
